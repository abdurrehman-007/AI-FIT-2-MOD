import json, sqlite3, tempfile, unittest, sys
from pathlib import Path
from unittest.mock import patch, Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from public_catalog import export_catalog
from app import create_app
from PIL import Image

class PublicCatalogTests(unittest.TestCase):
 def test_export_excludes_private_records_fields_images_and_paused_products(self):
  with tempfile.TemporaryDirectory() as folder:
   data=Path(folder)/'data';target=Path(folder)/'out';data.mkdir();(data/'images').mkdir()
   db=sqlite3.connect(data/'aifit.sqlite3');db.execute('CREATE TABLE documents(collection,id,body)')
   def put(c,i,r):db.execute('INSERT INTO documents VALUES(?,?,?)',(c,i,json.dumps(dict(id=i,**r))))
   put('stores','s',dict(name='Store',owner='secret-owner',baseline_orders=42))
   put('stores','off',dict(name='Paused',in_store_access_enabled=False))
   for i,kind in [('garment','garment'),('private','person'),('result','result')]:
    Image.new('RGB',(20,30)).save(data/'images'/i,format='JPEG');put('images',i,dict(kind=kind,owner='private-customer'))
   for i,img,st in [('a','garment','s'),('b','private','s'),('c','result','s'),('d','garment','off')]:
    put('products',i,dict(store=st,name=i,active=True,image=img,category='upper',price=10,sizes=['M'],stock=999))
   put('users','secret-user',dict(password='secret-hash'));put('events','event',dict(customer_key='secret-analytics'))
   db.commit();db.close();written=export_catalog(target,data)
   payload=json.loads((target/'public-catalog/catalog.json').read_text());s=json.dumps(payload)
   for private in ('secret-user','secret-hash','secret-analytics','private-customer','secret-owner','baseline_orders','stock'):self.assertNotIn(private,s)
   self.assertEqual(len([p for p in written if p.suffix=='.jpg']),1)
   self.assertTrue(payload['catalogs']['s']['products'][0]['catalog_image'])
   self.assertFalse(payload['catalogs']['s']['products'][1]['image'])
   self.assertEqual(payload['catalogs']['off']['products'],[])
   self.assertFalse(payload['catalogs']['off']['store']['customer_access_allowed'])
 def test_public_gpu_readiness_reports_only_boolean_and_fails_closed(self):
  with tempfile.TemporaryDirectory() as folder:
   client=create_app({'DATA_DIR':folder,'TESTING':True,'CATVTON_URL':'http://gpu.test','CATVTON_API_KEY':'secret'}).test_client()
   for ready in (True,False):
    response=Mock(status_code=200);response.json.return_value={'ready':ready,'key':'private'}
    with patch('requests.get',return_value=response):
     r=client.get('/api/generation-status');self.assertEqual(r.json,{'ready':ready});self.assertIn('no-store',r.headers['Cache-Control'])
   import requests
   with patch('requests.get',side_effect=requests.ConnectionError()):self.assertEqual(client.get('/api/generation-status').json,{'ready':False})

if __name__=='__main__':unittest.main()
