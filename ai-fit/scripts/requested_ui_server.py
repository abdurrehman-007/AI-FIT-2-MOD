"""Disposable role/preference/cancel browser fixture; never deploy."""
import sys,tempfile,io,time,threading
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import create_app
from PIL import Image
from flask import send_file

stream=io.BytesIO();Image.new('RGB',(160,240),'#af724c').save(stream,format='JPEG');content=stream.getvalue();cancelled=set();guard=threading.Lock()
with tempfile.TemporaryDirectory(prefix='aifit-requested-ui-') as folder:
 config={'DATA_DIR':folder,'TESTING':True,'CATVTON_URL':'http://gpu.test','CATVTON_API_KEY':'fixture','PUBLIC_SHARE_URL':'https://mobile.example.com'}
 app=create_app(config);client=app.test_client()
 def post(path,body):return client.post('/api'+path,json=body,headers={'X-CSRF-Token':client.get('/api/bootstrap').json['csrf']})
 post('/auth/register',{'name':'Master Fixture','email':'master@example.test','password':'FixturePassword123!'})
 sid=post('/store',{'name':'ABDUR REHMAN'}).json['store']['id'];app.store.put('settings','deployment',{'id':'deployment','single_store_id':sid,'master_uid':sid})
 for audience in ('male','female','unisex'):
  key=audience+'-garment';(Path(folder)/'images'/key).write_bytes(content);app.store.put('images',key,{'id':key,'kind':'garment','owner':sid,'created':time.time()})
  app.store.put('products',audience,{'id':audience,'store':sid,'sku':audience,'name':audience+' fixture shirt','category':'upper','audience':audience,'image':key,'sizes':['S','M','L'],'stock':10,'price':100,'active':True,'color':'#885533'})
 import os
 if os.environ.get('AIFIT_FIXTURE_INSIGHTS')=='1':
  for cat in ('upper','lower','overall'):
   for i in range(12):
    pid=f'{cat}-{i:02}';app.store.put('products',pid,{'id':pid,'store':sid,'sku':pid,'name':f'{cat} item {i:02}','category':cat,'audience':'unisex','image':'male-garment','sizes':['S','M','L','XL','XXL'],'stock':10,'price':100,'active':True})
    for n in range(i+1):
     eid=f'{pid}-{n}';app.store.put('events',eid,{'id':eid,'kind':'tryon','product':pid,'category':cat,'store':sid,'seconds':30,'time':time.time()})
 app=create_app(config)
 @app.get('/test-fixture')
 def fixture():return send_file(io.BytesIO(content),mimetype='image/jpeg')
 def gpu_post(url,**kwargs):
  if '/cancel/' in url:
   with guard:cancelled.add(url.rsplit('/',1)[-1])
   return Mock(status_code=200)
  key=kwargs['headers']['X-AIFIT-Request-ID']
  for _ in range(45):
   with guard:stopped=key in cancelled
   if stopped:
    r=Mock(status_code=409);r.json.return_value={'error':'Generation stopped.'};return r
   time.sleep(.05)
  r=Mock(content=content,status_code=200,headers={});r.raise_for_status.return_value=None;return r
 def gpu_get(url,**kwargs):
  r=Mock(status_code=200 if url.endswith('/health') else 404);r.json.return_value={'ready':True} if url.endswith('/health') else {};return r
 with patch('requests.post',side_effect=gpu_post),patch('requests.get',side_effect=gpu_get):app.run(host='127.0.0.1',port=5017,use_reloader=False)
