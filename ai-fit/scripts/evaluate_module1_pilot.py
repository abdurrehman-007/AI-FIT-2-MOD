"""Reproducible small synthetic-reference pilot, never a production accuracy score."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'instance/module1-metrics-2026-12-08'
SOURCES=ROOT.parent/'MODEL PICTURES'
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'.metrics-deps')]
from audit_upper_tryon import encode_request,source_version,keep_awake
from PIL import Image,ImageOps

# Fixed before generation or scoring. Two cases per gender per garment category.
SELECTION=[('male',22,'upper'),('male',23,'upper'),('female',8,'upper'),('female',26,'upper'),
 ('male',1,'lower'),('male',5,'lower'),('female',2,'lower'),('female',16,'lower'),
 ('male',13,'overall'),('male',7,'overall'),('female',1,'overall'),('female',3,'overall')]
def dump(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf8')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def fetch(url):
 for attempt in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AI-FIT-academic-evaluation'}),timeout=90) as r:return r.read()
  except Exception:
   if attempt==2:raise
   time.sleep(2)

def prepare():
 BASE.mkdir(parents=True,exist_ok=True)
 for folder in ['targets','outputs','metric-real','metric-generated']: (BASE/folder).mkdir(exist_ok=True)
 if (BASE/'manifest.json').exists():return json.loads((BASE/'manifest.json').read_text())
 entries=json.loads((SOURCES/'sources.json').read_text())
 info=json.loads(fetch('https://huggingface.co/api/datasets/curvton2/curvton2'))
 revision=info['sha']
 rows=[]
 for gender,index,category in SELECTION:
  person=next(x for x in entries if x['kind']=='person' and x['gender_category']==gender and x.get('pair')==index)
  cloth=next(x for x in entries if x['kind']=='outfit' and x['gender_category']==gender and x.get('pair')==index)
  for x in [person,cloth]:
   if sha(SOURCES/x['file'])!=x['sha256']:raise RuntimeError('Source hash changed '+x['file'])
  filename=cloth['source_url'].split('/')[-1]
  url=f'https://huggingface.co/datasets/curvton2/curvton2/resolve/{revision}/sample_dataset/easy/{gender}/tryon_image/{filename}'
  case=f'{gender}-{index:02d}-{category}'
  row=dict(case=case,gender=gender,category=category,person=str(SOURCES/person['file']),garment=str(SOURCES/cloth['file']),
           person_sha256=person['sha256'],garment_sha256=cloth['sha256'],target_url=url,target=str(BASE/'targets'/f'{case}.png'),
           upper_length='long' if gender=='female' and index==26 else 'standard')
  rows.append(row)
 def download(r):
  path=Path(r['target'])
  if not path.exists():path.write_bytes(fetch(r['target_url']))
  with Image.open(path) as im:im.verify()
  r['target_sha256']=sha(path)
  print('target_ready',r['case'],flush=True)
 with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(download,rows))
 manifest=dict(dataset='CURVTON-205K easy sample',revision=revision,date='2026-12-08',
  reference_type='synthetic corresponding target, not photographed real-world ground truth',
  source_url='https://huggingface.co/datasets/curvton2/curvton2',
  selection='Prespecified 12 paired cases, 6 male and 6 female, 4 upper, 4 lower, 4 overall. No score-based selection.',
  category_assignment='Manual from garment filename. Female 26 trench coat evaluated as long upper garment.',
  training_overlap='Unknown pretrained training overlap. This is not verified held-out evaluation.',
  protocol=dict(engine='auto',resolution=[512,512],resize='Full-frame RGB, EXIF transpose, PIL Lanczos, no crop or image registration',
    ssim='RGB mean, gaussian weights sigma=1.5, win_size=11, use_sample_covariance=False, data_range=1',
    psnr='RGB full-frame MSE, data_range=1, dB',lpips='alex backbone, version 0.1, tensors normalized to [-1,1]',
    fid='torch-fidelity TensorFlow-compatible Inception v3 pool3 2048 features',
    kid='torch-fidelity unbiased polynomial MMD, 100 random subsets, subset size=min(10, successful_n), seed=20261208'),
  cases=rows)
 dump(BASE/'manifest.json',manifest);return manifest

def generate(manifest):
 journal=BASE/'results.jsonl'
 existing={r['case']:r for r in [json.loads(l) for l in journal.read_text().splitlines()]} if journal.exists() else {}
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 version=source_version()
 key=(ROOT/'instance/gpu.key').read_text().strip()
 for spec in manifest['cases']:
  if spec['case'] in existing:continue
  if (BASE/'STOP').exists():return
  if source_version()!=version:raise RuntimeError('Inference source changed during benchmark')
  deadline=time.monotonic()+360
  while True:
   try:
    with opener.open('http://127.0.0.1:8001/health',timeout=8) as resp:health=json.load(resp)
    if health.get('ready'):
     if health['source_fingerprint']!=version:raise RuntimeError('Worker fingerprint mismatch')
     break
   except urllib.error.URLError:pass
   if time.monotonic()>deadline:raise RuntimeError('GPU worker unavailable after 6 minutes')
   time.sleep(2)
  payload,boundary=encode_request({'path':spec['person']},{'path':spec['garment'],'category':spec['category'],'upper_length':spec['upper_length'],'engine':'auto'})
  request=urllib.request.Request('http://127.0.0.1:8001/infer',data=payload,
   headers={'Authorization':'Bearer '+key,'Content-Type':'multipart/form-data; boundary='+boundary,
    'X-AIFIT-Audit-Case':hashlib.sha256(spec['case'].encode()).hexdigest()[:24]})
  row=dict(case=spec['case'],category=spec['category'],gender=spec['gender'],source_fingerprint=version,
           initial_health=health,status='pending')
  print('generating',spec['case'],flush=True);start=time.monotonic()
  try:
   with opener.open(request,timeout=480) as resp:
    data=resp.read();Image.open(io.BytesIO(data)).verify()
    out=BASE/'outputs'/f"{spec['case']}.jpg";out.write_bytes(data)
    row.update(status='generated',output=str(out),output_sha256=sha(out),headers={k:v for k,v in resp.headers.items() if k.lower().startswith('x-aifit')})
  except urllib.error.HTTPError as e:
   row.update(status='rejected',http_status=e.code,error=e.read().decode()[:1000])
  row['seconds']=round(time.monotonic()-start,3)
  with journal.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
  existing[spec['case']]=row
  print(json.dumps({k:row[k] for k in ['case','status','seconds']}),flush=True)

def score(manifest):
 import numpy as np
 import torch
 from skimage.metrics import structural_similarity,peak_signal_noise_ratio
 import lpips
 import torch_fidelity
 torch.set_num_threads(4)
 torch.hub.set_dir(str(BASE/'weight-cache'))
 rows=[json.loads(l) for l in (BASE/'results.jsonl').read_text().splitlines()]
 specs={s['case']:s for s in manifest['cases']}
 model=lpips.LPIPS(net='alex',version='0.1',verbose=False).eval()
 measures=[]
 for r in rows:
  if r['status']!='generated':continue
  spec=specs[r['case']]
  if sha(r['output'])!=r['output_sha256'] or sha(spec['target'])!=spec['target_sha256']:raise RuntimeError('Image hash changed')
  ims=[]
  for path in [spec['target'],r['output']]:
   with Image.open(path) as raw:im=ImageOps.exif_transpose(raw).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
   ims.append(im)
  ims[0].save(BASE/'metric-real'/f"{r['case']}.png");ims[1].save(BASE/'metric-generated'/f"{r['case']}.png")
  a,b=[np.asarray(im).astype(np.float32)/255 for im in ims]
  ta,tb=[torch.from_numpy(x.copy()).permute(2,0,1).unsqueeze(0)*2-1 for x in [a,b]]
  with torch.inference_mode():lp=float(model(ta,tb).item())
  measures.append(dict(case=r['case'],category=r['category'],gender=r['gender'],
   SSIM=float(structural_similarity(a,b,channel_axis=2,data_range=1,gaussian_weights=True,sigma=1.5,win_size=11,use_sample_covariance=False)),
   PSNR_dB=float(peak_signal_noise_ratio(a,b,data_range=1)),LPIPS_alex=lp,seconds=r['seconds'],
   backend=r['headers'].get('X-AIFIT-Backend'),attempts=r['headers'].get('X-AIFIT-Attempts')))
  print('scored',r['case'],flush=True)
 dump(BASE/'pair_metrics.json',measures)
 n=len(measures)
 dist={}
 if n>=2:
  dist=torch_fidelity.calculate_metrics(input1=str(BASE/'metric-generated'),input2=str(BASE/'metric-real'),cuda=False,
   isc=False,fid=True,kid=True,kid_subsets=100,kid_subset_size=min(10,n),rng_seed=20261208,
   cache_root=str(BASE/'feature-cache'),verbose=True)
 def stats(records):return {m:dict(mean=float(np.mean([r[m] for r in records])),sample_sd=float(np.std([r[m] for r in records],ddof=1)) if len(records)>1 else None) for m in ['SSIM','PSNR_dB','LPIPS_alex']}
 result=dict(title='AI-FIT Module 1 synthetic-reference pilot',date='2026-12-08',attempted=len(rows),planned=12,generated=n,
  rejections=[r for r in rows if r['status']!='generated'],paired_metrics=stats(measures) if n else {},distribution_metrics=dist,
  by_category={c:dict(n=len([r for r in measures if r['category']==c]),metrics=stats([r for r in measures if r['category']==c])) for c in ['upper','lower','overall'] if any(r['category']==c for r in measures)},
  versions={m:__import__(m).__version__ if hasattr(__import__(m),'__version__') else '0.1.4' for m in ['torch','torchvision','skimage','lpips','torch_fidelity']},
  manifest=str(BASE/'manifest.json'),source_fingerprints=sorted(set(r['source_fingerprint'] for r in rows)),
  limitations=['Small prespecified synthetic easy-subset pilot, not real-customer accuracy.',
   'Pretrained training-set overlap is unknown. No held-out guarantee.',
   'Paired scores summarize generated cases only. Rejections are reported separately.',
   'FID is strongly sample-limited here. KID is exploratory with small, overlapping subsets. Neither is a stable population estimate.',
   'Full-frame background and face similarity can mask garment defects. No garment-only ground-truth mask used.',
   'Scores are not comparable to authors full VITON-HD/DressCode benchmark protocols.',
   'No hyperparameter tuning or source-code modifications were performed for this pilot.'])
 dump(BASE/'metrics.json',result)
 if measures:
  with (BASE/'pair_metrics.csv').open('w',newline='',encoding='utf8') as f:
   writer=csv.DictWriter(f,fieldnames=list(measures[0]));writer.writeheader();writer.writerows(measures)
 print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['prepare','generate','score','all'],default='all');args=parser.parse_args()
 with keep_awake():
  manifest=prepare()
  if args.stage in ['generate','all']:generate(manifest)
  if args.stage in ['score','all']:score(manifest)
