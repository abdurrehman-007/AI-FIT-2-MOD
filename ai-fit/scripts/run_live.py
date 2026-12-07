"""Start AI-FIT with its approved fixed ngrok domain; no redeploy on restart."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sharing import save_public_site

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://ai-fit-2-mod.vercel.app'
ENDPOINT = 'https://sequel-siding-rebuilt.ngrok-free.dev'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def read(url):
    try:
        request = urllib.request.Request(url, headers={'ngrok-skip-browser-warning': '1'})
        with opener.open(request, timeout=5) as response:
            return json.load(response)
    except (OSError, ValueError, urllib.error.URLError):
        return None


def launch(arguments, name):
    with (ROOT / ('instance/' + name + '-output.log')).open('a') as out, (ROOT / ('instance/' + name + '-error.log')).open('a') as err:
        return subprocess.Popen(arguments, cwd=ROOT, stdout=out, stderr=err,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)


def wait_for(check, child, name):
    for _ in range(30):
        if check():
            return
        if child.poll() is not None:
            raise SystemExit(name + ' stopped. Check its logs in instance/.')
        time.sleep(1)
    raise SystemExit(name + ' is not ready. Check its logs in instance/.')


def main():
    os.chdir(ROOT)
    if not (ROOT / 'instance/ngrok.yml').is_file():
        raise SystemExit('Configure the free ngrok account first using scripts/configure_ngrok_window.py.')
    save_public_site(ROOT/'instance',SITE)
    subprocess.run([sys.executable, '-u', 'scripts/run_local.py', '--local-only'], cwd=ROOT, check=True)
    backend = read('http://127.0.0.1:5051/api/bootstrap')
    if backend and backend.get('public_url') != SITE:
        raise SystemExit('Port 5051 has different public URL settings. Ask for a backend configuration check.')
    if not backend:
        child = launch([sys.executable, '-u', 'scripts/run_public_backend.py', '--public-url', SITE, '--port', '5051'], 'public-backend')
        wait_for(lambda: read('http://127.0.0.1:5051/api/bootstrap'), child, 'Public backend')
    existing = read('http://127.0.0.1:4040/api/tunnels')
    matches = [t for t in (existing or {}).get('tunnels', []) if t.get('public_url') == ENDPOINT and t.get('config', {}).get('addr', '').rstrip('/') in ('http://127.0.0.1:5051', 'http://localhost:5051')]
    if not matches:
        if existing is not None:
            raise SystemExit('Another ngrok agent is using port 4040. It was not changed.')
        child = launch([str(ROOT / 'work/deployment-tools/ngrok/ngrok.exe'), 'http', 'http://127.0.0.1:5051', '--url', ENDPOINT,
                        '--config', str(ROOT / 'instance/ngrok.yml'), '--inspect=false', '--log', str(ROOT / 'instance/ngrok-agent.log'),
                        '--log-format', 'json', '--log-level', 'warn'], 'ngrok')
        wait_for(lambda: read(ENDPOINT + '/api/bootstrap'), child, 'Fixed ngrok tunnel')
    if not read(SITE + '/api/bootstrap'):
        raise SystemExit('Local services started, but the public website API is unavailable. Check internet and ngrok free-plan usage.')
    print('AI-FIT is ready: ' + SITE)
    print('The backend address stays fixed after restart. Keep this laptop and internet on.')
    print('No model, database or private image was uploaded to Vercel.')


if __name__ == '__main__':
    main()

