"""Public QR payload, restart persistence and safe local configuration checks."""
import io
import json
from pathlib import Path
import unittest
from PIL import Image
import test_app as app_tests
from app import create_app
from sharing import public_origin,save_public_site


class PublicQrTests(unittest.TestCase):
    setUp=app_tests.ApplicationTests.setUp
    tearDown=app_tests.ApplicationTests.tearDown
    post=app_tests.ApplicationTests.post
    register=app_tests.ApplicationTests.register
    store=app_tests.ApplicationTests.store
    product=app_tests.ApplicationTests.product

    def decode(self,response,size=None):
        try:import cv2,numpy as np
        except ImportError:self.skipTest('OpenCV is required for QR image decoding QA.')
        image=Image.open(io.BytesIO(response.data)).convert('L')
        if size:image=image.resize((size,size))
        return cv2.QRCodeDetector().detectAndDecode(np.asarray(image))[0]

    def test_local_browser_qr_and_kiosk_links_always_use_configured_public_https(self):
        st,p=self.product()
        self.app.config['PUBLIC_URL']='http://127.0.0.1:5050'
        response=self.client.get('/api/qr/'+st['id'],headers={
            'Host':'attacker.invalid','X-Forwarded-Host':'192.168.1.50:5050'})
        self.assertEqual(response.status_code,200)
        expected='https://mobile.example.com/?store='+st['id']
        self.assertEqual(self.decode(response),expected)
        self.assertIn('no-store',response.headers['Cache-Control'])
        access=self.client.get('/api/store/access').json
        self.assertEqual(access['mobile_url'],expected)
        self.assertEqual(access['kiosk_url'],'https://mobile.example.com/kiosk?store='+st['id'])
        self.assertEqual(self.client.get('/api/bootstrap').json['share_url'],'https://mobile.example.com')

    def test_public_origin_file_survives_restart_and_updates_without_restarting_app(self):
        st,p=self.product();self.app.config['PUBLIC_SHARE_URL']=''
        self.app.config['PUBLIC_URL']='http://127.0.0.1:5050'
        save_public_site(self.tmp.name,'https://first.example.com/')
        first=self.client.get('/api/qr/'+st['id'])
        self.assertEqual(self.decode(first),'https://first.example.com/?store='+st['id'])
        again=create_app({'TESTING':True,'DATA_DIR':self.tmp.name,'AUTH_BACKEND':'local',
            'STORAGE_BACKEND':'sqlite','PUBLIC_SHARE_URL':'','PUBLIC_URL':'http://127.0.0.1:5050'})
        self.assertEqual(self.decode(again.test_client().get('/api/qr/'+st['id'])),self.decode(first))
        save_public_site(self.tmp.name,'https://second.example.com')
        self.assertEqual(self.client.get('/api/bootstrap').json['share_url'],'https://second.example.com')
        self.assertTrue(self.decode(self.client.get('/api/qr/'+st['id'])).startswith('https://second.example.com/'))

    def test_unconfigured_or_invalid_share_origin_never_emits_localhost_qr(self):
        st,p=self.product();self.app.config.update(PUBLIC_SHARE_URL='',PUBLIC_URL='http://192.168.1.5:5050')
        response=self.client.get('/api/qr/'+st['id'])
        self.assertEqual(response.status_code,503)
        self.assertIn('live',response.json['error'].lower())
        self.assertIsNone(self.client.get('/api/bootstrap').json['share_url'])
        self.assertEqual(self.client.get('/api/products?store='+st['id']).status_code,200)
        for value in ('not json',json.dumps({'url':'https://127.0.0.1'})):
            (Path(self.tmp.name)/'public-site.json').write_text(value)
            self.assertEqual(self.client.get('/api/qr/'+st['id']).status_code,503)

    def test_pause_revokes_qr_and_public_customer_links_then_same_link_returns(self):
        st,p=self.product();guest=self.app.test_client()
        original=self.decode(guest.get('/api/qr/'+st['id']))
        token=self.client.get('/api/bootstrap').json['csrf']
        self.client.put('/api/store/access',json={'enabled':False},headers={'X-CSRF-Token':token})
        self.assertEqual(guest.get('/api/qr/'+st['id']).status_code,403)
        self.assertEqual(guest.get('/kiosk?store='+st['id']).status_code,403)
        self.assertEqual(guest.get('/api/products?store='+st['id']).json['products'],[])
        self.client.put('/api/store/access',json={'enabled':True},headers={'X-CSRF-Token':token})
        self.assertEqual(self.decode(guest.get('/api/qr/'+st['id'])),original)

    def test_downloaded_qr_decodes_after_phone_display_resize(self):
        st,p=self.product();response=self.client.get('/api/qr/'+st['id']+'?download=1')
        self.assertIn('attachment',response.headers['Content-Disposition'])
        for size in (320,400):
            self.assertEqual(self.decode(response,size),'https://mobile.example.com/?store='+st['id'])

    def test_public_origin_rejects_credentials_private_hosts_and_non_origin_urls(self):
        for value in ('http://example.com','https://localhost','https://router.local','https://127.0.0.1',
                      'https://192.168.1.5','https://[::1]','https://user:secret@example.com',
                      'https://example.com/path','https://example.com?token=x','https://example.com#x',
                      'https://example.com:bad',None):
            with self.subTest(value=value):self.assertIsNone(public_origin(value))
        self.assertEqual(public_origin('https://ai-fit-2-mod.vercel.app/'),'https://ai-fit-2-mod.vercel.app')


if __name__=='__main__':unittest.main()
