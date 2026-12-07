"""Disposable UI fixture server. GPU output is mocked; never deploy this script."""
import sys,tempfile,io,os
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import create_app
from flask import send_file
from PIL import Image
out=io.BytesIO();Image.new('RGB',(256,384),'#336699').save(out,format='JPEG');fixture=out.getvalue()
with tempfile.TemporaryDirectory(prefix='aifit-full-ui-') as folder:
    app=create_app({'DATA_DIR':folder,'TESTING':True,'AUTH_BACKEND':'local','STORAGE_BACKEND':'sqlite','CATVTON_URL':'http://mock-gpu.test','PUBLIC_SHARE_URL':'https://mobile.example.com','PUBLIC_URL':'https://mobile.example.com'})
    @app.get('/test-fixture')
    def image_fixture():return send_file(io.BytesIO(fixture),mimetype='image/jpeg')
    response=Mock(content=fixture,status_code=200,headers={'Content-Type':'image/jpeg'})
    response.raise_for_status.return_value=None
    def gpu_get(url,**kwargs):
        result=Mock(status_code=200 if url.endswith('/health') else 404)
        result.json.return_value={'ready':True} if url.endswith('/health') else {}
        return result
    with patch('requests.post',return_value=response),patch('requests.get',side_effect=gpu_get):
        app.run(host='127.0.0.1',port=int(os.environ.get('AIFIT_TEST_PORT','5013')),use_reloader=False)
