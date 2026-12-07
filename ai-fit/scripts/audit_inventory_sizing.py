"""Verify live inventory sizing in an isolated DB; no physical-fit accuracy claim."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app import create_app
from storage import Store
from sizing import SIZES, REQUIRED, chart_fields, store_charts


def run(store_name, output):
    live=Store(ROOT/'instance')
    matches=[s for s in live.all('stores') if s.get('name','').casefold()==store_name.casefold()]
    if len(matches)!=1:
        raise ValueError('Choose one exact retailer store name.')
    original=matches[0]
    products=[p for p in live.all('products') if p.get('store')==original['id'] and p.get('active')]
    snapshot=json.dumps({'store':original,'products':products},sort_keys=True)
    chart_snapshot=store_charts(original)
    source_hash=hashlib.sha256(snapshot.encode()).hexdigest()
    outcomes=[];guard_checks=0
    with tempfile.TemporaryDirectory(prefix='aifit-sizing-inventory-') as directory:
        app=create_app({'TESTING':True,'DATA_DIR':directory,'AUTH_BACKEND':'local',
                        'STORAGE_BACKEND':'sqlite','MODEL_PATH':'','CATVTON_URL':''})
        client=app.test_client()
        # Customer access is enabled in the disposable fixture only.
        fixture=deepcopy(original)
        fixture['in_store_access_enabled']=True
        fixture['customer_access_enabled']=True
        app.store.put('stores',fixture['id'],fixture)
        for product in products:app.store.put('products',product['id'],product)
        profiles={x['id']:x for x in json.loads((ROOT/'datasets/pakistan_charts/verified_presets.json').read_text())}

        def request(body):
            csrf=client.get('/api/bootstrap').json['csrf']
            return client.post('/api/size',json=body,headers={'X-CSRF-Token':csrf})

        for product in products:
            category=product['category'];profile=profiles.get(product.get('size_chart_profile'))
            chart=profile['charts'][category] if profile else chart_snapshot[category]
            fields=chart_fields(chart,category)
            results=[]
            for size in SIZES:
                body={'product':product['id'],'category':category,'consent':True,'units':'in',
                      'height_feet':5,'height_inches':8,'weight':65,**chart[size]}
                response=request(body)
                assert response.status_code==200,(product['name'],response.status_code)
                result=response.json
                assert result['size'] in product['sizes']
                if size in product['sizes']:assert result['size']==size,(product['name'],size,result['size'])
                assert result['category']==category and result['units']=='in'
                assert result['fields']==fields
                assert result['confidence'] is None and result['fit_basis']=='Chart-estimated'
                assert len(result['advice']['dimensions'])==len(fields)
                results.append(result['size'])
            assert [SIZES.index(s) for s in results]==sorted(SIZES.index(s) for s in results)
            outcomes.append({'product':product['name'],'category':category,'chart_centres':len(results),
                             'recommendations':results,'chart_basis':profile['name'] if profile else original.get('chart_status','legacy converted chart')})
        for category in REQUIRED:
            product=next(p for p in products if p['category']==category)
            chart=chart_snapshot[category]
            body={'product':product['id'],'category':category,'consent':True,'units':'in',
                  'height_feet':5,'height_inches':8,'weight':65,**chart['M']}
            for patch in ({'consent':False},{'units':'cm'},{'weight':float('nan')},
                          {REQUIRED[category][0]:None},{'category':'upper' if category!='upper' else 'lower'}):
                response=request({**body,**patch})
                assert response.status_code==400,(category,patch,response.status_code)
                guard_checks+=1
        # Raw measurements must not appear in analytics events.
        events=app.store.all('events')
        forbidden={'height','weight','chest','waist','hips','measurements','advice','deltas'}
        assert all(not forbidden.intersection(row) for row in events)
    after={'store':live.get('stores',original['id']),
           'products':[live.get('products',p['id']) for p in products]}
    assert json.dumps(after,sort_keys=True)==snapshot,'Production inventory/chart changed during validation.'
    report={'status':'passed','store':store_name,'source_snapshot_sha256':source_hash,
            'active_products':len(products),'category_counts':{c:sum(p['category']==c for p in products) for c in REQUIRED},
            'chart_centre_requests':sum(x['chart_centres'] for x in outcomes),'invalid_request_checks':guard_checks,
            'raw_measurements_absent_from_analytics':True,'production_data_unchanged':True,
            'scope':'Software/chart consistency only; not independent physical-fit validation.',
            'fitting_accuracy':None,'production_fitting_model_established':False,'products':outcomes}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='products'}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--store',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();run(args.store,args.output)
