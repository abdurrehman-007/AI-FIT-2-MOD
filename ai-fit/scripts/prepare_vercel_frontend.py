"""Build a static-only Vercel package; private app data and GPU weights stay local."""
import argparse,hashlib,ipaddress,json,shutil,subprocess
from pathlib import Path
from urllib.parse import urlsplit
from public_catalog import export_catalog
ROOT=Path(__file__).resolve().parents[1]

def backend_origin(value):
    url=urlsplit(value)
    if url.scheme!='https' or not url.hostname or url.username or url.password or url.query or url.fragment or url.path not in ('','/'):
        raise ValueError('Use the public HTTPS backend origin without credentials, path or query.')
    if url.hostname in ('localhost','127.0.0.1') or url.hostname.endswith('.local'):
        raise ValueError('The backend must be publicly reachable, not localhost.')
    try:
        address=ipaddress.ip_address(url.hostname)
    except ValueError:pass
    else:
        if not address.is_global:raise ValueError('A private IP cannot be reached from Vercel.')
    return value.rstrip('/')

def prepare(origin,destination=None):
    origin=backend_origin(origin);target=Path(destination or ROOT/'deploy/vercel-frontend').resolve()
    if not target.is_relative_to(ROOT/'deploy'):raise ValueError('Build output must stay inside this project deploy directory.')
    files={Path('index.html'):ROOT/'templates/index.html'}
    allowed={'.css','.js','.webp','.png','.svg','.jpg','.jpeg','.ico','.woff','.woff2','.ttf'}
    for source in (ROOT/'static').rglob('*'):
        if source.is_file() and source.suffix.lower() in allowed:files[Path('static')/source.relative_to(ROOT/'static')]=source
    expected={str(p).replace('\\','/') for p in files}|{'vercel.json','deployment-manifest.json','.gitignore','.vercel/project.json','.vercel/README.txt'}
    if target.exists():
        unexpected=[p for p in target.rglob('*') if p.is_file() and str(p.relative_to(target)).replace('\\','/') not in expected and 'public-catalog' not in p.relative_to(target).parts[:1]]
        if unexpected:raise ValueError('Unexpected deployment files found; review them before packaging: '+', '.join(str(p.name) for p in unexpected))
    target.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for relative,source in files.items():
        output=target/relative;output.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,output)
        manifest.append({'path':relative.as_posix(),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'bytes':output.stat().st_size})
    # Rebuild the explicit public-only snapshot. Never include instance/ itself.
    old_catalog=target/'public-catalog'
    if old_catalog.exists():
        assert old_catalog.resolve().parent==target and old_catalog.name=='public-catalog'
        shutil.rmtree(old_catalog)
    for relative in export_catalog(target,ROOT/'instance'):
        output=target/relative
        manifest.append({'path':relative.as_posix(),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'bytes':output.stat().st_size})
    csp="default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'self'"
    config={'$schema':'https://openapi.vercel.sh/vercel.json','framework':None,'buildCommand':None,'outputDirectory':'.',
      'rewrites':[{'source':'/api/:path*','destination':origin+'/api/:path*'},{'source':'/media/:path*','destination':origin+'/media/:path*'},{'source':'/kiosk','destination':'/index.html'}],
      'headers':[{'source':'/(.*)','headers':[{'key':'X-Content-Type-Options','value':'nosniff'},{'key':'Referrer-Policy','value':'same-origin'},{'key':'Content-Security-Policy','value':csp}]},
        {'source':'/api/:path*','headers':[{'key':'Cache-Control','value':'private, no-store'}]},
        {'source':'/media/:path*','headers':[{'key':'Cache-Control','value':'private, no-store'}]}]}
    if urlsplit(origin).hostname.endswith(('.ngrok-free.dev','.ngrok-free.app')):
        # ngrok documents this header for API clients on its free tier.
        # Set it on the upstream request, including image requests, rather
        # than returning it as an ineffective browser response header.
        common=config.pop('headers')
        config.pop('rewrites')
        config['routes']=[
            {'src':'/(.*)','headers':{h['key']:h['value'] for h in common[0]['headers']},'continue':True},
            {'src':'/(api|media)/(.*)','headers':{'Cache-Control':'private, no-store'},'continue':True},
            *[{'src':'/'+prefix+'/(.*)','dest':origin+'/'+prefix+'/$1',
              'transforms':[{'type':'request.headers','op':'set','target':{'key':'ngrok-skip-browser-warning'},'args':'1'}]}
              for prefix in ('api','media')],
            {'src':'/kiosk','dest':'/index.html'},
            {'handle':'filesystem'}]
    (target/'vercel.json').write_text(json.dumps(config,indent=2),encoding='utf8')
    try:commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    except (OSError,subprocess.CalledProcessError):commit='unavailable'
    evidence={'architecture':'Always available Vercel public catalog; online authenticated laptop Flask API -> local CUDA GPU service',
      'backend':origin,'source_commit':commit,'note':'Deploys the current asset snapshot, including uncommitted changes. No models, private photos, database, session keys or credentials are included.','files':manifest}
    (target/'deployment-manifest.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
    return {'directory':str(target),'public_files':len(manifest),'bytes':sum(row['bytes'] for row in manifest),'backend':origin}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--backend-url',required=True)
    args=parser.parse_args();print(json.dumps(prepare(args.backend_url)))
