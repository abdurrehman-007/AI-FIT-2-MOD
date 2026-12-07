import sys,threading,time,unittest,types
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from progress import Progress,GenerationCancelled
sys.modules.setdefault('model',types.ModuleType('model'))
if 'model.SCHP' not in sys.modules:
    fake=types.ModuleType('model.SCHP');fake.SCHP=object;sys.modules['model.SCHP']=fake
import local_windows as service

class CancellationTests(unittest.TestCase):
 def test_step_cancellation_bypasses_throttle_and_never_reaches_100(self):
  p=Progress();key='a'*32;p.start(key);callback=p.steps(key,20,20,80);callback(1,20);self.assertTrue(p.cancel(key))
  with self.assertRaises(GenerationCancelled):callback(2,20)
  p.finish(key,True);self.assertEqual(p.snapshot(key)['status'],'cancelled');self.assertLess(p.snapshot(key)['percent'],100)
 def test_cancel_endpoint_requires_auth_and_tombstone_blocks_late_infer(self):
  p=Progress();key='b'*32;client=service.app.test_client()
  with patch.object(service,'progress',p):
   self.assertEqual(client.post('/cancel/'+key).status_code,401)
   self.assertEqual(client.post('/cancel/'+key,headers={'Authorization':'Bearer '+service.KEY}).status_code,200)
   self.assertEqual(client.post('/infer',headers={'Authorization':'Bearer '+service.KEY,'X-AIFIT-Request-ID':key}).status_code,409)
 def test_queued_cancellation_releases_waiter_without_taking_active_lock(self):
  p=Progress();key='c'*32;p.start(key);lock=threading.Lock();lock.acquire();cancelled=[]
  with patch.object(service,'progress',p),patch.object(service,'lock',lock),patch.object(service,'foreground_waiting',0):
   def wait():
    try:service.acquire_slot(timeout=2,cancel_key=key)
    except GenerationCancelled:cancelled.append(True)
   t=threading.Thread(target=wait);t.start()
   for _ in range(100):
    if service.foreground_waiting:break
    time.sleep(.005)
   p.cancel(key);t.join(1);self.assertFalse(t.is_alive());self.assertTrue(cancelled);self.assertEqual(service.foreground_waiting,0);self.assertTrue(lock.locked())
  lock.release()

if __name__=='__main__':unittest.main()
