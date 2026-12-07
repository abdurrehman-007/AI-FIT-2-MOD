"""Exercise real local GPU cancellation and recovery in a disposable store."""
import io,json,sys,tempfile,time,uuid
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app import create_app

def main():
 src=json.loads((ROOT/'instance/day1-day2-v52/top-12-inputs.json').read_text())
 url='http://127.0.0.1:8001'
 headers={'Authorization':'Bearer '+(ROOT/'instance/gpu.key').read_text().strip()}
 health=requests.get(url+'/health',timeout=5).json()
 assert health['ready'] and health['cancellation_supported']
 with tempfile.TemporaryDirectory(dir=ROOT/'instance') as folder:
  app=create_app({'DATA_DIR':folder,'TESTING':True,'CATVTON_URL':url,'CATVTON_API_KEY':headers['Authorization'][7:]})
  m=app.test_client();c=app.test_client()
  def post(c,route,body):
   return c.post('/api/'+route,json=body,headers={'X-CSRF-Token':c.get('/api/bootstrap').json['csrf']})
  def upload(c,path,kind):
   r=c.post('/api/uploads',data={'file':(io.BytesIO(Path(path).read_bytes()),'fixture.jpg'),'kind':kind,'wearer_audience':'male','consent':'true'},headers={'X-CSRF-Token':c.get('/api/bootstrap').json['csrf']})
   assert r.status_code in (200,201),r.json
   return r.json['id']
  for client,name in [(m,'retailer'),(c,'shopper')]:
   assert post(client,'auth/register',{'email':name+'@example.test','password':uuid.uuid4().hex,'name':name}).status_code in (200,201)
  sid=post(m,'store',{'name':'Quality check'}).json['store']['id']
  gar=upload(m,src['product']['path'],'garment');person=upload(c,src['person']['path'],'person')
  app.store.put('products','shirt',{**src['product'],'store':sid,'id':'shirt','image':gar,'audience':'male'})
  def submit():
   key=uuid.uuid4().hex
   assert post(c,'tryon',{'product':'shirt','photo':person,'request_id':key,'async':True}).status_code==202
   return key
  def until(fn,seconds):
   end=time.monotonic()+seconds
   while time.monotonic()<end:
    x=fn()
    if x:return x
    time.sleep(.25)
   raise TimeoutError('test condition not reached')
  k=submit()
  def generating():
   r=c.get('/api/tryon-progress/'+k).json
   if r['status']!='running':raise RuntimeError(str(r))
   return r if r['stage']=='generating' and r['percent']>=21 else None
  stage=until(generating,320);start=time.monotonic()
  assert post(c,'tryon-cancel/'+k,{}).json['gpu_cancel_requested']
  until(lambda:requests.get(url+'/progress/'+k,headers=headers,timeout=3).json().get('status')=='cancelled',90)
  delay=round(time.monotonic()-start,2)
  assert c.get('/api/tryon-history').json['history']==[]
  start=time.monotonic();k2=submit()
  def completed():
   r=c.get('/api/tryon-progress/'+k2).json
   if r['status']=='failed':raise RuntimeError(str(r))
   return r if r['status']=='complete' else None
  ok=until(completed,360);elapsed=round(time.monotonic()-start,2)
  assert len(c.get('/api/tryon-history').json['history'])==1
  assert c.get(ok['result']['url']).status_code==200
  assert post(c,'auth/logout',{}).status_code==200
  for key in (person,ok['result']['id']):assert not app.store.get('images',key) and not (Path(folder)/'images'/key).exists()
  assert (Path(folder)/'images'/gar).exists()
  result=dict(passed=True,real_gpu=True,cancelled_at_percent=stage['percent'],cancel_confirmation_seconds=delay,recovery_generation_seconds=elapsed,logout_removed_source_and_result=True,inventory_preserved=True)
  (ROOT/'reports/REAL_GPU_CANCEL_RECOVERY.json').write_text(json.dumps(result,indent=2))
  print(json.dumps(result))
if __name__=='__main__':main()
