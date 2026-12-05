import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import prepare_vercel_frontend as build

class DeploymentPackageTests(unittest.TestCase):
 def test_ngrok_proxy_sets_request_header_for_api_and_private_images(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);(root/'templates').mkdir();(root/'static').mkdir()
   (root/'templates/index.html').write_text('<html>AI-FIT</html>')
   with patch.object(build,'ROOT',root),patch.object(build.subprocess,'check_output',return_value='test-commit\n'):
    result=build.prepare('https://assigned.ngrok-free.dev')
   config=json.loads((Path(result['directory'])/'vercel.json').read_text())
   self.assertNotIn('rewrites',config);self.assertNotIn('headers',config)
   routes=[r for r in config['routes'] if 'transforms' in r]
   self.assertEqual(len(routes),2)
   for route in routes:
    self.assertTrue(route['dest'].startswith('https://assigned.ngrok-free.dev/'))
    self.assertEqual(route['transforms'][0],{'type':'request.headers','op':'set','target':{'key':'ngrok-skip-browser-warning'},'args':'1'})
   self.assertEqual(config['routes'][1]['headers']['Cache-Control'],'private, no-store')
 def test_proxy_origin_rejects_credentials_local_addresses_and_http(self):
  for value in ('http://example.com','https://localhost','https://192.168.1.3','https://user:password@example.com','https://example.com/path','https://example.com?key=secret'):
   with self.subTest(value=value),self.assertRaises(ValueError):build.backend_origin(value)
  self.assertEqual(build.backend_origin('https://a.trycloudflare.com/'),'https://a.trycloudflare.com')
 def test_only_static_assets_are_packaged_not_private_data_or_credentials(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);(root/'templates').mkdir();(root/'static').mkdir();(root/'instance').mkdir()
   (root/'templates/index.html').write_text('<html>AI-FIT</html>');(root/'static/app.js').write_text('console.log("public");')
   (root/'static/.env').write_text('secret');(root/'instance/session.key').write_text('private')
   with patch.object(build,'ROOT',root),patch.object(build.subprocess,'check_output',return_value='test-commit\n'):
    result=build.prepare('https://backend.example.test')
   package=Path(result['directory']);files={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
   self.assertEqual(files,{'index.html','static/app.js','vercel.json','deployment-manifest.json'})
   config=json.loads((package/'vercel.json').read_text());self.assertEqual(config['rewrites'][0]['destination'],'https://backend.example.test/api/:path*')
   self.assertIn('no-store',config['headers'][1]['headers'][0]['value'])

if __name__=='__main__':unittest.main()
