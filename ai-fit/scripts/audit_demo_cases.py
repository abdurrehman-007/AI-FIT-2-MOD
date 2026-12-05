"""Checkpointed local demo cases, including a generated-look -> next garment chain."""
import argparse,hashlib,json,sys,time,urllib.request,urllib.error
from pathlib import Path
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from storage import Store
from audit_upper_tryon import source_version,ensure_service,encode_request,pair_id,save_json,digest,keep_awake,load_results

def run(output):
 output.mkdir(parents=True,exist_ok=True);(output/'outputs').mkdir(exist_ok=True)
 db=Store(ROOT/'instance');sid='6aa9b8d9ce1b81f62542402f1fd245f290f8d086216e48946e5009e2989536f3'
 products=[p for p in db.all('products') if p.get('store')==sid and p.get('active')]
 version=source_version();opener=urllib.request.build_opener(urllib.request.ProxyHandler({}));key=(ROOT/'instance/gpu.key').read_text().strip()
 specs=[('upper-green','male/male_person_19.png','Forest Green Twill Shirt','upper'),
 ('upper-blue','Class/usman.jpeg','blue shirt','upper'),('upper-polo','female/female_person_03.png','Test Male 20 - Polo Shirt','upper'),
 ('upper-cocoa','Class/abd 2.jpeg','Cocoa Twill Button-Down Shirt','upper'),
 ('lower-dress-pants','Class/usman.jpeg','Test Male 01 - Dress Pants','lower'),
 ('lower-sweatpants','female/female_person_02.png',"Test Female 21 - Women'S Sweatpants",'lower'),
 ('lower-history-chain','@upper-green','Test Male 02 - Jeans','lower'),
 ('lower-invalid-crop','!Class/usman.jpeg','Test Male 01 - Dress Pants','lower')]
 journal=output/'results.jsonl'
 results={r['tag']:r for r in load_results(journal).values()}
 if any(r.get('source_version')!=version for r in results.values()):raise RuntimeError('Inference version changed; use a new audit output folder.')
 for tag,source,name,category in specs:
  if tag in results:continue
  if (output/'STOP').exists():break
  if source.startswith('@'):
   previous=results.get(source[1:],{})
   if not previous.get('output'):
    row={'tag':tag,'case':hashlib.sha256((tag+version).encode()).hexdigest()[:24],'source_version':version,'category':category,'status':'blocked_by_source_case','error':'The previous generated-look case has no generated output to reuse.'}
    with journal.open('a') as f:f.write(json.dumps(row)+'\n')
    results[tag]=row;continue
   path=output/previous['output']
  else:
   path=ROOT.parent/'MODEL PICTURES'/source.lstrip('!')
   if source.startswith('!'):
    photo=ImageOps.exif_transpose(Image.open(path)).convert('RGB');photo=photo.crop((0,0,photo.width,photo.height//2));path=output/'deliberate-upper-only-crop.jpg';photo.save(path,quality=95)
  p=next(p for p in products if p['name']==name and p['category']==category)
  product={**p,'path':str(ROOT/'instance/images'/p['image'])};product['sha256']=digest(Path(product['path']))
  photo={'name':source,'path':str(path),'sha256':digest(path)}
  case=pair_id(photo,product,version);save_json(output/(tag+'-inputs.json'),{'person':photo,'product':product,'source_version':version})
  save_json(output/'progress.json',{'status':'running','active':tag,'finished':len(results),'total':len(specs),'quality':'Visual review pending; case counts are not accuracy.'})
  ensure_service(opener,version);payload,boundary=encode_request(photo,product)
  request=urllib.request.Request('http://127.0.0.1:8001/infer',data=payload,headers={'Authorization':'Bearer '+key,'Content-Type':'multipart/form-data; boundary='+boundary,'X-AIFIT-Audit-Case':case})
  row={'tag':tag,'case':case,'source':source,'garment':name,'category':category,'source_version':version,'deliberately_invalid':source.startswith('!')};start=time.monotonic()
  while True:
   try:
    with opener.open(request,timeout=360) as response:
     content=response.read();Image.open(__import__('io').BytesIO(content)).verify()
     relative='outputs/'+case+'.jpg';(output/relative).write_bytes(content)
     row.update(status='technical_pass_needs_visual_review',output=relative,engine=response.headers.get('X-AIFIT-Backend'),attempts=response.headers.get('X-AIFIT-Attempts'))
    break
   except urllib.error.HTTPError as error:
    content=error.read()
    if error.code in (429,503):time.sleep(3);continue
    try:message=json.loads(content).get('error','Generation rejected')
    except ValueError:message='HTTP '+str(error.code)
    if error.code>=500:raise RuntimeError(message)
    row.update(status='generation_rejected',error=message,http_status=error.code);break
  row['seconds']=round(time.monotonic()-start,2)
  with journal.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n');f.flush()
  results[tag]=row;print(json.dumps(row),flush=True)
 save_json(output/'progress.json',{'status':'complete' if len(results)==len(specs) else 'checkpointed','finished':len(results),'total':len(specs),'quality':'Human/visual approval remains separate from technical completion.'})

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=ROOT/'instance/day1-day2-demo-2026-12-04');parser.add_argument('--wait-for-service',action='store_true');args=parser.parse_args()
 output=args.output.resolve();output.mkdir(parents=True,exist_ok=True)
 with (output/'run.lock').open('a+b') as lock:
  if sys.platform=='win32':
   import msvcrt
   if lock.seek(0,2)==0:lock.write(b'0');lock.flush()
   lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   if args.wait_for_service:
    deadline=time.monotonic()+180;opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while True:
     try:ensure_service(opener,source_version());break
     except (urllib.error.URLError,RuntimeError):
      if time.monotonic()>=deadline:raise RuntimeError('The matching GPU service did not become ready.')
      save_json(output/'progress.json',{'status':'waiting_for_gpu_startup'});time.sleep(2)
   with keep_awake():run(output)
  except Exception as error:
   save_json(output/'progress.json',{'status':'error','error':str(error),'quality':'Audit stopped; no completion claim.'})
   raise
