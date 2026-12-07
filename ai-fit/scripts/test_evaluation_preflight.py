import unittest,json
from unittest.mock import patch
import evaluation_preflight as preflight

class PreflightTests(unittest.TestCase):
 def test_shared_public_url_is_used_instead_of_local_bind_url(self):
  class Response:
   def __init__(self,data):self.data=data
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def read(self):return json.dumps(self.data).encode()
  class Opener:
   def open(self,url,timeout):return Response({'ready':True,'busy':False,'queued':0} if url.endswith('/health') else {'tryon_ready':True,'public_url':'http://127.0.0.1:5050','share_url':'https://ai-fit-2-mod.vercel.app'})
  with patch.object(preflight.urllib.request,'build_opener',return_value=Opener()):r=preflight.check()
  self.assertTrue(r['passed']);self.assertEqual(next(c for c in r['checks'] if c['check']=='Mobile QR address')['state'],'pass')
 def test_unavailable_services_do_not_report_readiness(self):
  with patch.object(preflight.urllib.request,'build_opener') as build:
   build.return_value.open.side_effect=OSError('unavailable');self.assertFalse(preflight.check()['passed'])

if __name__=='__main__':unittest.main()
