"""Start the local GPU service and web app, preserving logs for troubleshooting."""
import os
import argparse
import ipaddress
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
import urllib.error
from startup_errors import gpu_startup_error

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
env = os.environ.copy()
parser = argparse.ArgumentParser(description='Start AI-FIT locally or enable same-Wi-Fi browser access.')
parser.add_argument('--lan-ip', help='Optional private Wi-Fi IPv4 address for a local network preview.')
parser.add_argument('--local-only',action='store_true',help='Run local services without starting the configured public connection.')
args = parser.parse_args()
if not args.local_only and not args.lan_ip and (ROOT/'instance/ngrok.yml').is_file():
    # Existing VS Code commands should also bring up internet mobile access.
    # The live launcher calls back with --local-only to avoid recursion.
    subprocess.run([sys.executable,'-u',str(ROOT/'scripts/run_live.py')],cwd=ROOT,check=True)
    raise SystemExit(0)
if args.lan_ip:
    try:
        address = ipaddress.IPv4Address(args.lan_ip)
        if not address.is_private or address.is_loopback or address.is_link_local or address.is_unspecified or address.is_multicast:
            raise ValueError()
    except ValueError:
        parser.error('--lan-ip must be the laptop private network IPv4 address, not localhost.')
    env['AIFIT_WEB_HOST'] = '0.0.0.0'
env.pop('PYTHONPATH', None)
env.setdefault('AIFIT_SPEED_PROFILE','balanced')
env.update(AIFIT_EXISTING_PROJECT=str(ROOT / '.external'),
           HF_HUB_CACHE=str(ROOT / '.models' / 'hf-cache'),
           HF_HOME=str(ROOT / '.models' / 'hf-home'),
           HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
port = os.environ.get('PORT', '5050')
web_url = 'http://127.0.0.1:' + port
env['PORT'] = port
env.setdefault('PUBLIC_URL', web_url)
if args.lan_ip:
    env['PUBLIC_URL'] = 'http://' + str(address) + ':' + port
# local_windows.py expects PROJECT/CatVTON.
logs = ROOT / 'instance'
logs.mkdir(exist_ok=True)
if os.name == 'nt':
    import msvcrt
    startup_lock = (logs / 'launcher.lock').open('a+b')
    if startup_lock.seek(0,2) == 0:
        startup_lock.write(b'0')
        startup_lock.flush()
    startup_lock.seek(0)
    try:
        msvcrt.locking(startup_lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:
        raise SystemExit('AI-FIT startup is already in progress. Wait for its ready message.')
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def ready(url):
    try:
        with opener.open(url, timeout=3) as response:
            return response.status == 200
    except urllib.error.HTTPError as error:
        # Renderer switching can briefly leave the active pipeline unset.
        # A busy AI-FIT worker already owns the port and must not be duplicated.
        if url=='http://127.0.0.1:8001/health' and error.code==503:
            try:
                payload=json.load(error)
                return payload.get('busy') is True and payload.get('cancellation_supported') is True
            except (ValueError,OSError,AttributeError):
                pass
        return False
    except Exception:
        return False

def start(script, name, variables):
    out = (logs / (name + '-output.log')).open('a')
    err = (logs / (name + '-error.log')).open('a')
    return subprocess.Popen([sys.executable, '-u', script], cwd=ROOT, env=variables,
                            stdout=out, stderr=err,
                            creationflags=subprocess.CREATE_NO_WINDOW)

if not ready('http://127.0.0.1:8001/health'):
    gpu_error_log=logs/'gpu-error.log'
    gpu_error_offset=gpu_error_log.stat().st_size if gpu_error_log.exists() else 0
    gpu = start('gpu_service/local_windows.py', 'gpu', env)
    print('Loading GPU model. Logs: instance/gpu-error.log', flush=True)
    for _ in range(180):
        if ready('http://127.0.0.1:8001/health'):
            break
        if gpu.poll() is not None:
            raise SystemExit(gpu_startup_error(gpu_error_log,gpu_error_offset))
        time.sleep(2)
    else:
        raise SystemExit('GPU startup timed out. See instance/gpu-error.log')
env['CATVTON_URL'] = 'http://127.0.0.1:8001'
env['CATVTON_API_KEY'] = (logs / 'gpu.key').read_text().strip()
if args.lan_ip and ready(web_url + '/'):
    try:
        with opener.open(web_url + '/api/bootstrap', timeout=5) as response:
            active_public_url = json.load(response).get('public_url')
    except Exception:
        active_public_url = None
    if active_public_url != env['PUBLIC_URL']:
        raise SystemExit('An existing website uses different QR settings. Stop only the AI-FIT app.py process, then rerun LAN mode. Leave the GPU service running.')
if not ready(web_url + '/'):
    web = start('app.py', 'app', env)
    for _ in range(30):
        if ready(web_url + '/'):
            break
        if web.poll() is not None:
            raise SystemExit('App startup failed. See instance/app-error.log')
        time.sleep(1)
    else:
        raise SystemExit('App startup timed out. See instance/app-error.log')
print('GPU ready. Open ' + web_url, flush=True)
if args.lan_ip:
    print('Optional local network preview: ' + env['PUBLIC_URL'], flush=True)
try:
    with opener.open(web_url+'/api/bootstrap',timeout=5) as response:
        mobile=json.load(response).get('share_url')
    if mobile:print('Internet mobile / QR website: '+mobile,flush=True)
    else:print('Internet QR needs live setup: use START-AI-FIT-LIVE.bat.',flush=True)
except Exception:pass
