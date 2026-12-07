"""Checkpointed local GPU audit of explicit person/product cases, not accuracy."""
import argparse
import json
from pathlib import Path
import sys
import time
import urllib.request
import urllib.error
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from storage import Store
from audit_upper_tryon import source_version, ensure_service, encode_request, pair_id, digest, save_json, load_results, keep_awake


def run(plan, output):
    specs=json.loads(plan.read_text(encoding='utf8'))
    output.mkdir(parents=True,exist_ok=True);(output/'outputs').mkdir(exist_ok=True)
    version=source_version();opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    key=(ROOT/'instance/gpu.key').read_text().strip();db=Store(ROOT/'instance')
    journal=output/'results.jsonl';rows={r['tag']:r for r in load_results(journal).values()}
    if any(r.get('source_version')!=version for r in rows.values()):
        raise RuntimeError('Inference version changed; choose a new audit output folder.')
    save_json(output/'plan.json',{'version':version,'cases':specs,'note':'Technical completion is separate from visual/team approval.'})
    for spec in specs:
        tag=spec['tag']
        if tag in rows:continue
        if (output/'STOP').exists():break
        if source_version()!=version:raise RuntimeError('Inference source changed during audit.')
        source=spec['photo']
        if source.startswith('@'):
            previous=rows[source[1:]]
            if not previous.get('output'):raise RuntimeError('Generated input is unavailable: '+source)
            path=output/previous['output']
        else:
            path=ROOT.parent/'MODEL PICTURES'/source.lstrip('!')
            if source.startswith('!'):
                image=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
                image=image.crop((0,0,image.width,image.height//2));path=output/(tag+'-crop.jpg');image.save(path,quality=95)
        product=db.get('products',spec['product_id'])
        if not product or not product.get('active'):raise RuntimeError('Selected inventory changed: '+tag)
        engine=spec.get('engine','auto')
        if engine not in ('auto','fashn','deco','catvton'):
            raise ValueError('Unsupported audit engine: '+str(engine))
        product={**product,'path':str(ROOT/'instance/images'/product['image']),'audit_debug':True,'engine':engine}
        product['sha256']=digest(Path(product['path']))
        photo={'name':source,'path':str(path),'sha256':digest(path)}
        case=pair_id(photo,product,version)
        save_json(output/(tag+'-inputs.json'),{'person':photo,'product':product,'source_version':version})
        save_json(output/'progress.json',{'status':'running','active':tag,'finished':len(rows),'total':len(specs),'quality':'Visual/team review required.'})
        payload,boundary=encode_request(photo,product)
        request=urllib.request.Request('http://127.0.0.1:8001/infer',data=payload,headers={'Authorization':'Bearer '+key,'Content-Type':'multipart/form-data; boundary='+boundary,'X-AIFIT-Audit-Case':case})
        row={'tag':tag,'case':case,'source':source,'product':product['name'],'product_id':product['id'],'category':product['category'],'source_version':version};start=time.monotonic()
        while True:
            if (output/'STOP').exists():return
            try:
                # A foreground shopper can switch renderers between audit
                # cases. /health briefly returns 503 while weights move;
                # retry it just like GPU admission, without losing the batch.
                ensure_service(opener,version)
                with opener.open(request,timeout=360) as response:
                    content=response.read()
                    import io
                    Image.open(io.BytesIO(content)).verify()
                    relative='outputs/'+case+'.jpg';(output/relative).write_bytes(content)
                    row.update(status='technical_pass_needs_visual_review',output=relative,engine=response.headers.get('X-AIFIT-Backend'),attempts=response.headers.get('X-AIFIT-Attempts'))
                break
            except urllib.error.HTTPError as error:
                content=error.read()
                if error.code in (429,503):time.sleep(3);continue
                try:message=json.loads(content).get('error','Generation rejected')
                except ValueError:message='HTTP '+str(error.code)
                if error.code>=500:raise RuntimeError(message)
                row.update(status='generation_rejected',http_status=error.code,error=message);break
        row['seconds']=round(time.monotonic()-start,2)
        with journal.open('a',encoding='utf8') as stream:stream.write(json.dumps(row)+'\n');stream.flush()
        rows[tag]=row;print(json.dumps(row),flush=True)
    save_json(output/'progress.json',{'status':'complete' if len(rows)==len(specs) else 'checkpointed','finished':len(rows),'total':len(specs),'quality':'Visual/team approval remains separate.'})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/'run.lock').open('a+b') as lock:
        if sys.platform=='win32':
            import msvcrt
            if lock.seek(0,2)==0:lock.write(b'0');lock.flush()
            lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            deadline=time.monotonic()+180;opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            while True:
                try:ensure_service(opener,source_version());break
                except (urllib.error.URLError,RuntimeError):
                    if time.monotonic()>deadline:raise RuntimeError('Matching GPU worker did not become ready.')
                    time.sleep(2)
            with keep_awake():run(args.plan,args.output)
        except Exception as error:
            save_json(args.output/'progress.json',{'status':'error','error':str(error)})
            raise
