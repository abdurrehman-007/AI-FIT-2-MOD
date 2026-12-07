"""Read-only evaluation readiness checks; never starts inference or changes data."""
import argparse
import json
from pathlib import Path
import sys
import urllib.request
from urllib.parse import urlparse


def check(web_url='http://127.0.0.1:5050', gpu_url='http://127.0.0.1:8001'):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    rows = []
    def record(name, state, detail):
        rows.append(dict(check=name, state=state, detail=detail))
    def fetch(url):
        with opener.open(url, timeout=10) as response:
            return json.load(response)
    try:
        gpu = fetch(gpu_url.rstrip('/')+'/health')
        record('GPU ready', 'pass' if gpu.get('ready') else 'fail', gpu.get('backend', 'unknown'))
        record('GPU slot', 'warning' if gpu.get('busy') or gpu.get('queued') else 'pass',
               dict(busy=gpu.get('busy'), queued=gpu.get('queued')))
        record('GPU configuration', 'pass', dict(gpu=gpu.get('gpu'), profile=gpu.get('speed_profile'),
               fingerprint=gpu.get('source_fingerprint')))
    except Exception as error:
        record('GPU ready', 'fail', type(error).__name__+': '+str(error))
    try:
        web = fetch(web_url.rstrip('/')+'/api/bootstrap')
        record('Website connected to inference', 'pass' if web.get('tryon_ready') else 'fail',
               'Configuration check only; live output requires a separate case.')
        public = web.get('share_url') or web.get('public_url','')
        host = urlparse(public).hostname
        record('Mobile QR address', 'warning' if host in ('127.0.0.1','localhost',None) else 'pass', public)
        record('Physical device test', 'manual', 'Phone store opening over mobile data was reported separately; full physical upload/result/kiosk handover still needs team confirmation.')
    except Exception as error:
        record('Website ready', 'fail', type(error).__name__+': '+str(error))
    record('Image fidelity', 'manual', 'Compare person/reference/result; HTTP success is not visual acceptance.')
    record('Demo evidence', 'manual', 'Use reviewed private examples; stop background audit before presenting.')
    return dict(passed=not any(r['state']=='fail' for r in rows), checks=rows,
                scope='Read-only readiness; does not certify image quality, physical fit, permissions or mobile reachability.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web-url',default='http://127.0.0.1:5050')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    report=check(args.web_url)
    text=json.dumps(report,indent=2)
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(text,encoding='utf-8')
    sys.exit(0 if report['passed'] else 1)
