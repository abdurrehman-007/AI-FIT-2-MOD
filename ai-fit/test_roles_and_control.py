import io,tempfile,time,threading,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from PIL import Image
from app import create_app

def photo():
 out=io.BytesIO();Image.new('RGB',(128,192),'green').save(out,format='JPEG');out.seek(0);return out

class RolesAndControlTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.config={'DATA_DIR':self.temp.name,'TESTING':True,'CATVTON_URL':'http://gpu.test','CATVTON_API_KEY':'fixture'}
  self.app=create_app(self.config);self.master=self.app.test_client()
  self.post(self.master,'/auth/register',{'name':'Master','email':'master@example.test','password':'FixturePassword123!'})
  self.sid=self.post(self.master,'/store',{'name':'ABDUR REHMAN'}).json['store']['id']
  self.app.store.put('settings','deployment',{'id':'deployment','single_store_id':self.sid,'master_uid':self.sid})
  self.app=create_app(self.config);self.master=self.app.test_client();self.post(self.master,'/auth/login',{'email':'master@example.test','password':'FixturePassword123!'})
  garment=self.upload(self.master,'garment').json['id']
  for audience in ('male','female','unisex'):
   self.app.store.put('products',audience,{'id':audience,'store':self.sid,'name':audience+' garment','sku':audience,'category':'upper','audience':audience,'image':garment,'active':True,'price':100,'sizes':['M'],'stock':10})
  self.customer=self.app.test_client();self.post(self.customer,'/auth/register',{'name':'Shopper','email':'customer@example.test','password':'FixturePassword123!','role':'master','store':self.sid})
 def tearDown(self):self.temp.cleanup()
 def post(self,client,path,body):
  csrf=client.get('/api/bootstrap').json['csrf'];return client.post('/api'+path,json=body,headers={'X-CSRF-Token':csrf})
 def upload(self,client,kind='person',audience='male'):
  csrf=client.get('/api/bootstrap').json['csrf'];return client.post('/api/uploads',data={'kind':kind,'consent':'true','wearer_audience':audience,'file':(photo(),'photo.jpg')},headers={'X-CSRF-Token':csrf})
 def gpu(self):
  r=Mock(content=photo().getvalue(),status_code=200,headers={});r.raise_for_status.return_value=None;return r
 def test_master_role_single_store_and_customer_cannot_escalate(self):
  b=self.customer.get('/api/bootstrap').json;self.assertEqual(b['user']['role'],'customer');self.assertIsNone(b['user']['store']);self.assertEqual([s['id'] for s in b['stores']],[self.sid]);self.assertEqual(b['default_store'],self.sid)
  self.assertEqual(self.master.get('/api/bootstrap').json['user']['role'],'master')
  for path in ('/api/analytics','/api/store/access'):self.assertEqual(self.customer.get(path).status_code,403)
  self.assertEqual(self.post(self.customer,'/store',{'name':'Unauthorized'}).status_code,403)
  self.assertEqual(self.upload(self.customer,'garment').status_code,403)
  self.assertEqual(self.customer.get('/api/products?store=demo').status_code,404)
  self.assertEqual(len(self.customer.get('/api/products').json['products']),3)
 def test_declared_audience_is_enforced_before_gpu_and_reuse_preserves_it(self):
  self.assertEqual(self.upload(self.customer,audience='').status_code,400)
  p=self.upload(self.customer,audience='male').json
  with patch('requests.post',return_value=self.gpu()) as infer:
   self.assertEqual(self.post(self.customer,'/tryon',{'photo':p['id'],'product':'female'}).status_code,400);infer.assert_not_called()
   for product in ('male','unisex'):
    out=self.post(self.customer,'/tryon',{'photo':p['id'],'product':product});self.assertEqual(out.status_code,200)
   reused=self.post(self.customer,'/tryon-history/'+out.json['id']+'/use',{'consent':True})
   self.assertEqual(reused.json['wearer_audience'],'male');self.assertEqual(self.app.store.get('images',reused.json['id'])['wearer_audience'],'male')
 def test_logout_deletes_four_session_results_but_not_inventory_or_other_session(self):
  p=self.upload(self.customer).json
  with patch('requests.post',return_value=self.gpu()):
   for _ in range(4):self.assertEqual(self.post(self.customer,'/tryon',{'photo':p['id'],'product':'male'}).status_code,200)
  looks=self.customer.get('/api/tryon-history').json['history'];self.assertEqual(len(looks),4)
  second=self.app.test_client();self.post(second,'/auth/login',{'email':'customer@example.test','password':'FixturePassword123!'});other=self.upload(second).json['id']
  inventory=self.app.store.get('products','male').copy();garment=inventory['image']
  self.assertEqual(self.post(self.customer,'/auth/logout',{}).status_code,200)
  for key in [p['id'],*[r['id'] for r in looks]]:
   self.assertIsNone(self.app.store.get('images',key));self.assertFalse((Path(self.temp.name)/'images'/key).exists())
  self.assertTrue((Path(self.temp.name)/'images'/other).exists());self.assertTrue((Path(self.temp.name)/'images'/garment).exists());self.assertEqual(self.app.store.get('products','male'),inventory)
  self.post(self.customer,'/auth/login',{'email':'customer@example.test','password':'FixturePassword123!'});self.assertEqual(self.customer.get('/api/tryon-history').json['history'],[])
 def test_cancel_owns_job_and_discards_late_gpu_result(self):
  p=self.upload(self.customer).json;entered=threading.Event();gate=threading.Event();rid='b'*32
  def response(url,**kwargs):
   if '/cancel/' in url:return Mock(status_code=200)
   entered.set();gate.wait(3);return self.gpu()
  with patch('requests.post',side_effect=response):
   try:
    self.assertEqual(self.post(self.customer,'/tryon',{'photo':p['id'],'product':'male','async':True,'request_id':rid}).status_code,202);self.assertTrue(entered.wait(1))
    self.assertEqual(self.post(self.master,'/tryon-cancel/'+rid,{}).status_code,404)
    self.assertEqual(self.post(self.customer,'/tryon-cancel/'+rid,{}).json['status'],'cancelled')
    self.assertEqual(self.customer.get('/api/tryon-progress/'+rid).json['status'],'cancelled')
   finally:gate.set()
   for _ in range(200):
    if not any(t.name=='tryon-'+rid for t in threading.enumerate()):break
    time.sleep(.01)
  self.assertEqual(self.customer.get('/api/tryon-history').json['history'],[]);self.assertFalse(any(r.get('kind')=='result' for r in self.app.store.all('images')))
 def test_cancel_racing_final_save_removes_orphan_file_and_event(self):
  person=self.upload(self.customer).json;original=self.app.store.compare_update
  def race(collection,key,field,expected,fields):
   if collection=='tryon_jobs' and fields.get('status')=='complete':original(collection,key,field,expected,{'status':'cancelled','finished':time.time()})
   return original(collection,key,field,expected,fields)
  with patch('requests.post',return_value=self.gpu()),patch.object(self.app.store,'compare_update',side_effect=race):
   self.assertEqual(self.post(self.customer,'/tryon',{'photo':person['id'],'product':'male'}).status_code,409)
  self.assertFalse(any(r.get('kind')=='result' for r in self.app.store.all('images')));self.assertFalse(any(r.get('kind')=='tryon' for r in self.app.store.all('events')))
 def test_logout_during_inference_cannot_resurrect_private_history(self):
  person=self.upload(self.customer).json;entered=threading.Event();gate=threading.Event();rid='d'*32
  def infer(url,**kwargs):
   if '/cancel/' in url:return Mock(status_code=200)
   entered.set();gate.wait(3);return self.gpu()
  with patch('requests.post',side_effect=infer):
   try:
    self.post(self.customer,'/tryon',{'photo':person['id'],'product':'male','async':True,'request_id':rid});self.assertTrue(entered.wait(1))
    self.assertEqual(self.post(self.customer,'/auth/logout',{}).status_code,200)
   finally:gate.set()
   for _ in range(200):
    if not any(t.name=='tryon-'+rid for t in threading.enumerate()):break
    time.sleep(.01)
  self.assertEqual(self.app.store.get('tryon_jobs',rid)['status'],'cancelled');self.assertFalse(any(r.get('owner')==person.get('owner','') and r.get('kind')=='result' for r in self.app.store.all('images')))
  self.post(self.customer,'/auth/login',{'email':'customer@example.test','password':'FixturePassword123!'});self.assertEqual(self.customer.get('/api/tryon-history').json['history'],[])

if __name__=='__main__':unittest.main()
