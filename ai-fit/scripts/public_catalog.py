"""Export only publicly browsable inventory, never accounts or personal images."""
import json, sqlite3, hashlib
from pathlib import Path
from datetime import datetime, timezone
import sys
from contextlib import closing
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sizing import store_charts, validate_charts, DEFAULT_CHARTS

PRODUCT_FIELDS=('id','store','sku','name','category','audience','price','sizes','color','sample','image','reference_view','sleeve_length','upper_length','surface')

def export_catalog(target, data_dir=None):
    data=Path(data_dir or ROOT/'instance')
    database=data/'aifit.sqlite3'
    if not database.exists():return []
    with closing(sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        def rows(collection):
            return [json.loads(row[0]) for row in db.execute('SELECT body FROM documents WHERE collection=?',(collection,))]
        stores=rows('stores');products=rows('products');images={r['id']:r for r in rows('images')}
    presets={r['id']:r for r in json.loads((ROOT/'datasets/pakistan_charts/verified_presets.json').read_text(encoding='utf-8'))}
    result={'version':1,'published_at':datetime.now(timezone.utc).isoformat(),'stores':[],'catalogs':{},'default_store':stores[0]['id'] if len(stores)==1 else next((s['id'] for s in stores if s.get('name')=='ABDUR REHMAN'),'demo')}
    written=[]
    for store in stores:
        sid=store['id'];enabled=store.get('in_store_access_enabled',True) is True
        public={k:store[k] for k in ('id','name')}
        public.update(charts=store_charts(store),chart_units='in',chart_status=store.get('chart_status','Retailer reference; verify fit'),customer_access_allowed=enabled,in_store_access_enabled=enabled)
        result['stores'].append({k:public[k] for k in ('id','name')})
        catalog=[]
        for product in products:
            if not enabled or product.get('store')!=sid or not product.get('active'):continue
            row={k:product[k] for k in PRODUCT_FIELDS if k in product}
            image=images.get(product.get('image'))
            row['image']=''
            if image and image.get('kind')=='garment':
                source=data/'images'/image['id']
                # Reject traversal and publish only verified catalog image records.
                if source.parent.resolve()==(data/'images').resolve() and source.is_file():
                    content=source.read_bytes()
                    from PIL import Image
                    import io
                    try:
                        with Image.open(io.BytesIO(content)) as check:check.verify()
                    except Exception:continue
                    # Public browsing thumbnails only; original references stay local
                    # for inference. Re-encoding also drops EXIF/location metadata.
                    with Image.open(io.BytesIO(content)) as original:
                        thumbnail=original.convert('RGBA');thumbnail.thumbnail((512,640))
                        background=Image.new('RGB',thumbnail.size,'white');background.paste(thumbnail,mask=thumbnail.getchannel('A'))
                        encoded=io.BytesIO();background.save(encoded,format='JPEG',quality=86,optimize=True);content=encoded.getvalue()
                    suffix='.jpg'
                    relative=Path('public-catalog/images')/(hashlib.sha256(content).hexdigest()+suffix)
                    output=target/relative;output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(content)
                    if relative not in written:written.append(relative)
                    row['image']=image['id'];row['catalog_image']='/'+relative.as_posix()
            preset=presets.get(product.get('size_chart_profile',''))
            if preset and product['category'] in preset['charts']:
                row['size_chart_reference']={k:preset[k] for k in ('id','name','source_url','verified_on','population','limitations')}
                row['size_chart_reference']['chart']=validate_charts({**DEFAULT_CHARTS,**preset['charts']})[product['category']]
            catalog.append(row)
        result['catalogs'][sid]={'store':public,'products':catalog}
    relative=Path('public-catalog/catalog.json');output=target/relative;output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');written.append(relative)
    return written
