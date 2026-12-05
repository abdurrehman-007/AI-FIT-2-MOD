"""Authenticated laptop API for the Vercel demo; CUDA remains on localhost."""
import argparse,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from prepare_vercel_frontend import backend_origin
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--public-url',required=True);parser.add_argument('--port',type=int,default=5051)
args=parser.parse_args();public=backend_origin(args.public_url)
if not 1024<=args.port<=65535:parser.error('Choose a valid local port.')
key=(ROOT/'instance/gpu.key').read_text().strip()
from app import create_app
from waitress import serve
app=create_app({'DATA_DIR':str(ROOT/'instance'),'CATVTON_URL':'http://127.0.0.1:8001','CATVTON_API_KEY':key,
    'PUBLIC_URL':public,'SESSION_COOKIE_SECURE':True})
print('Serving the Vercel demo backend on local port '+str(args.port)+'. GPU credentials remain server-side.',flush=True)
serve(app,host='127.0.0.1',port=args.port,threads=8)
