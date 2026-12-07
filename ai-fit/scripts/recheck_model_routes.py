import requests,sqlite3,json,io,time,uuid,sys
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
root=Path(__file__).resolve().parents[1]
src=root.parent/'MODEL PICTURES/Class/usman.jpeg'
out=root/'instance/model-route-review-20261207';out.mkdir(exist_ok=True)
headers={'Authorization':'Bearer '+(root/'instance/gpu.key').read_text().strip()}
with sqlite3.connect(root/'instance/aifit.sqlite3') as db: ps=[json.loads(r[0]) for r in db.execute("select body from documents where collection='products'")]
report=[]
for name in (sys.argv[1:] or ('Forest Green Twill Shirt','Shadow Black Hooded Puffer Jacket')):
 p=next(p for p in ps if p['name']==name and p.get('active'))
 start=time.monotonic()
 r=requests.post('http://127.0.0.1:8001/infer',headers={**headers,'X-AIFIT-Request-ID':uuid.uuid4().hex},files={'person':('person.jpg',src.read_bytes(),'image/jpeg'),'garment':('garment.jpg',(root/'instance/images'/p['image']).read_bytes(),'image/jpeg')},data={'category':'upper','sleeve_length':'long','upper_length':'standard','surface':p.get('surface','auto')},timeout=360)
 row=dict(garment=name,status=r.status_code,seconds=round(time.monotonic()-start,1),backend=r.headers.get('X-AIFIT-Backend'),steps=r.headers.get('X-AIFIT-Steps'))
 if r.status_code==200:
  path=out/(name.replace(' ','_')+'.jpg');path.write_bytes(r.content);row['output']=str(path)
 else:row['error']=r.text[:300]
 report.append(row);print(json.dumps(row),flush=True)
(root/'reports/MODEL_ROUTE_RECHECK_AFTER.json').write_text(json.dumps(report,indent=2))
canvas=Image.new('RGB',(900,680),'white');draw=ImageDraw.Draw(canvas)
for n,row in enumerate(report):
 p=next(p for p in ps if p['name']==row['garment'] and p.get('active'))
 draw.text((5,n*340),row['garment']+' '+str(row['backend']),fill='black')
 for i,f in enumerate((src,root/'instance/images'/p['image'],row.get('output',''))):
  if f and Path(f).is_file():canvas.paste(ImageOps.contain(Image.open(f).convert('RGB'),(295,310)),(i*300,n*340+25))
canvas.save(out/'comparison.jpg')
