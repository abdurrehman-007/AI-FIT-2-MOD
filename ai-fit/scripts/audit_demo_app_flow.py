"""Real local GPU through app upload/jobs/history, in an isolated private DB."""
import io
import argparse
import json
from pathlib import Path
import sys
import time
import uuid
from collections import Counter

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import create_app
from gpu_service.runtime_fingerprint import runtime_fingerprint
from audit_upper_tryon import save_json,keep_awake


def main(folder=None, source=None, specs=None):
    folder=folder or ROOT/'instance/day1-day2-app-flow'
    source=source or ROOT/'instance/day1-day2-v52'
    data=folder/'data';folder.mkdir(parents=True,exist_ok=True)
    version=runtime_fingerprint(ROOT)
    app=create_app({'TESTING':True,'DATA_DIR':str(data),'AUTH_BACKEND':'local','STORAGE_BACKEND':'sqlite',
        'CATVTON_URL':'http://127.0.0.1:8001','CATVTON_API_KEY':(ROOT/'instance/gpu.key').read_text().strip()})
    client=app.test_client()
    def post(path,body):
        csrf=client.get('/api/bootstrap').json['csrf']
        return client.post('/api'+path,json=body,headers={'X-CSRF-Token':csrf})
    account={'name':'Isolated demo verification','email':'demo-flow@example.test','password':'PrivateFixtureOnly123!abc'}
    registered=post('/auth/register',account)
    if registered.status_code!=200:
        assert post('/auth/login',account).status_code==200
    user=client.get('/api/bootstrap').json['user']
    if not user.get('store'):
        assert post('/store',{'name':'Isolated demo verification'}).status_code==200
        user=client.get('/api/bootstrap').json['user']
    specs=specs or [('app-green','top-01'),('app-blue','top-12'),('app-cocoa','top-03'),
           ('app-brown-pants','bottom-01'),('app-sweatpants','bottom-03'),
           ('app-fresh-jeans','bottom-04'),('app-history-jeans','bottom-02')]
    import requests
    health=requests.get(app.config['CATVTON_URL']+'/health',timeout=5)
    health.raise_for_status()
    if health.json().get('ready') is not True:raise RuntimeError('Start the local GPU before testing garments.')
    rows={r['tag']:r for r in map(json.loads,(folder/'results.jsonl').read_text().splitlines())} if (folder/'results.jsonl').exists() else {}
    if any(r.get('source_version')!=version for r in rows.values()):
        raise RuntimeError('Inference version changed; use a new output folder.')
    for tag,original in specs:
        if tag in rows:continue
        if (folder/'STOP').exists():break
        if runtime_fingerprint(ROOT)!=version:
            raise RuntimeError('Inference version changed during the app audit.')
        meta=json.loads((source/(original+'-inputs.json')).read_text())
        if tag=='app-history-jeans':
            previous=rows['app-green'];reused=post('/tryon-history/'+previous['result']['id']+'/use',{'consent':True})
            assert reused.status_code==200,reused.status_code
            photo=reused.json
            assert (data/'images'/photo['id']).read_bytes()==(data/'images'/previous['result']['id']).read_bytes()
        else:
            csrf=client.get('/api/bootstrap').json['csrf']
            response=client.post('/api/uploads',data={'kind':'person','consent':'true','wearer_audience':meta.get('wearer_audience',''),'file':(io.BytesIO(Path(meta['person']['path']).read_bytes()),'person.png')},headers={'X-CSRF-Token':csrf})
            assert response.status_code==200,response.status_code
            photo=response.json
        product={**meta['product'],'store':user['store'],'id':'fixture-'+original,'active':True}
        image='fixture-'+original+'-garment';(data/'images'/image).write_bytes(Path(product['path']).read_bytes())
        product['image']=image;app.store.put('products',product['id'],product)
        app.store.put('images',image,dict(id=image,owner=user['id'],kind='garment',created=time.time()))
        save_json(folder/(tag+'-inputs.json'),{'person':{'path':str(data/'images'/photo['id']),'name':tag},'product':{**product,'path':str(data/'images'/image)}})
        rid=uuid.uuid4().hex;start=time.monotonic();response=post('/tryon',{'photo':photo['id'],'product':product['id'],'consent':True,'async':True,'request_id':rid})
        assert response.status_code==202,response.status_code
        save_json(folder/'progress.json',{'status':'running','active':tag,'finished':len(rows),'total':len(specs)})
        deadline=time.monotonic()+480
        while True:
            progress=client.get('/api/tryon-progress/'+rid)
            assert progress.status_code==200
            state=progress.json
            if state['status'] in ('complete','failed'):break
            if time.monotonic()>deadline:raise RuntimeError('App-flow generation timed out.')
            time.sleep(1)
        row={'tag':tag,'source_case':original,'category':product['category'],'product':product['name'],'seconds':round(time.monotonic()-start,2),'source_version':runtime_fingerprint(ROOT),'status':state['status']}
        if state['status']=='complete':
            assert state['percent']==100 and state.get('result')
            result=state['result'];media=client.get(result['url']);assert media.status_code==200
            out=folder/(tag+'.jpg');out.write_bytes(media.data);row.update(output=out.name,result=result)
            history=client.get('/api/tryon-history').json['history'];assert any(r['id']==result['id'] for r in history)
            assert app.test_client().get(result['url']).status_code in (401,403,404)
        else:row['error']=state.get('error','Generation failed')
        with (folder/'results.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
        rows[tag]=row;print(json.dumps({k:v for k,v in row.items() if k!='result'}),flush=True)
    summary=client.get('/api/analytics').json
    expected=sum(r['status']=='complete' for r in rows.values())
    assert summary['tryons']==expected
    expected_categories=dict(Counter(r['category'] for r in rows.values() if r['status']=='complete'))
    assert summary['category_interest']==expected_categories
    save_json(folder/'progress.json',{'status':'complete' if len(rows)==len(specs) else 'checkpointed','finished':len(rows),'total':len(specs),'successful':expected,'isolated_store_analytics':summary['category_interest'],'note':'Actual model calls and app processing; production accounts and analytics were not changed. Visual/team approval remains separate.'})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'instance/day1-day2-v52')
    parser.add_argument('--output',type=Path,default=ROOT/'instance/day1-day2-app-flow')
    parser.add_argument('--cases',type=Path,help='Private JSON list of [app tag, source audit tag] pairs.')
    args=parser.parse_args()
    specs=json.loads(args.cases.read_text()) if args.cases else None
    if specs is not None and (not isinstance(specs,list) or not specs or any(
            not isinstance(row,list) or len(row)!=2 or not all(isinstance(x,str) and x and
            all(c.isalnum() or c=='-' for c in x) for x in row) for row in specs)):
        raise ValueError('Use a nonempty list of [tag, source-case] pairs with simple names.')
    folder=args.output.resolve();folder.mkdir(parents=True,exist_ok=True)
    with (folder/'run.lock').open('a+b') as lock:
        if sys.platform=='win32':
            import msvcrt
            if lock.seek(0,2)==0:lock.write(b'0');lock.flush()
            lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        with keep_awake():main(folder,args.source.resolve(),specs)
