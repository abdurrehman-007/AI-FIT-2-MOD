import unittest
from unittest.mock import patch
from app import create_app
import test_app as app_tests


class StoreAccessTests(unittest.TestCase):
    setUp=app_tests.ApplicationTests.setUp
    tearDown=app_tests.ApplicationTests.tearDown
    post=app_tests.ApplicationTests.post
    register=app_tests.ApplicationTests.register
    store=app_tests.ApplicationTests.store
    product=app_tests.ApplicationTests.product

    def toggle(self,enabled,client=None,**extra):
        c=client or self.client
        token=c.get('/api/bootstrap').json['csrf']
        return c.put('/api/store/access',json={'enabled':enabled,**extra},headers={'X-CSRF-Token':token})

    def body(self,p):
        return {'product':p['id'],'consent':True,'units':'in','height_feet':5,'height_inches':8,'weight':65,'chest':38,'waist':32}

    def test_default_on_and_switch_persists_without_changing_charts(self):
        st,p=self.product();before=self.app.store.get('stores',st['id'])['charts']
        self.assertTrue(self.client.get('/api/store/access').json['enabled'])
        self.assertEqual(self.toggle(False).status_code,200)
        again=create_app({'TESTING':True,'DATA_DIR':self.tmp.name,'STORAGE_BACKEND':'sqlite'})
        self.assertFalse(again.store.get('stores',st['id'])['in_store_access_enabled'])
        self.assertEqual(again.store.get('stores',st['id'])['charts'],before)
        token=self.client.get('/api/bootstrap').json['csrf']
        self.assertEqual(self.client.put('/api/store/settings',json={'baseline_orders':1},headers={'X-CSRF-Token':token}).status_code,200)
        self.assertFalse(self.client.get('/api/store/access').json['enabled'])

    def test_permission_csrf_and_boolean_validation(self):
        self.product()
        outsider=self.app.test_client()
        self.assertEqual(self.toggle(False,outsider).status_code,401)
        self.register('outsider-access@example.test',outsider)
        self.assertEqual(self.toggle(False,outsider).status_code,403)
        self.assertEqual(self.client.put('/api/store/access',json={'enabled':False}).status_code,403)
        for invalid in ('false',0,None,[]):
            self.assertEqual(self.toggle(invalid).status_code,400)
        self.assertTrue(self.client.get('/api/store/access').json['enabled'])

    def test_off_blocks_old_links_and_direct_customer_apis_but_owner_can_manage(self):
        st,p=self.product();guest=self.app.test_client()
        self.register('customer-access@example.test',guest)
        self.assertTrue(guest.get('/api/products?store='+st['id']).json['products'])
        self.toggle(False)
        public=guest.get('/api/products?store='+st['id']).json
        self.assertEqual(public['products'],[])
        self.assertFalse(public['store']['customer_access_allowed'])
        self.assertEqual(guest.get('/kiosk?store='+st['id']).status_code,403)
        self.assertEqual(guest.get('/api/qr/'+st['id']).status_code,403)
        self.assertEqual(self.post('/size',self.body(p),guest).status_code,403)
        self.app.config['CATVTON_URL']='http://gpu.test'
        with patch('requests.post') as gpu:
            self.assertEqual(self.post('/tryon',{'product':p['id']},guest).status_code,403)
            gpu.assert_not_called()
        self.assertTrue(self.client.get('/api/products?store='+st['id']).json['products'])
        self.assertEqual(self.post('/size',self.body(p)).status_code,200)
        self.assertEqual(self.client.get('/kiosk?store='+st['id']).status_code,200)
        self.assertTrue(guest.get('/api/products?store=demo').json['products'])

    def test_on_restores_same_customer_links_and_size_requests(self):
        st,p=self.product();guest=self.app.test_client()
        self.toggle(False);self.toggle(True)
        self.assertTrue(guest.get('/api/products?store='+st['id']).json['products'])
        self.assertEqual(guest.get('/api/qr/'+st['id']).status_code,200)
        self.assertEqual(guest.get('/kiosk?store='+st['id']).status_code,200)
        self.assertEqual(self.post('/size',self.body(p),guest).status_code,200)

    def test_other_retailer_cannot_target_this_store(self):
        st,p=self.product();self.toggle(False)
        other=self.app.test_client();self.register('second-owner@example.test',other)
        second=self.post('/store',{'name':'Other store'},other).json['store']
        response=self.toggle(True,other,store=st['id'])
        self.assertEqual(response.json['store'],second['id'])
        self.assertFalse(self.app.store.get('stores',st['id'])['in_store_access_enabled'])
        self.assertTrue(other.get('/api/store-access/'+second['id']).json['enabled'])

    def test_field_updates_preserve_pause_and_replace_removed_chart_columns(self):
        st,p=self.product()
        self.toggle(False)
        chart={'M':{'chest':38,'waist':32,'sleeve':24}}
        self.app.store.update_fields('stores',st['id'],{'temporary_chart':chart})
        self.app.store.update_fields('stores',st['id'],{'temporary_chart':{'M':{'chest':38,'waist':32}}})
        saved=self.app.store.get('stores',st['id'])
        self.assertFalse(saved['in_store_access_enabled'])
        self.assertNotIn('sleeve',saved['temporary_chart']['M'])
        self.assertEqual(saved['name'],st['name'])
        self.assertFalse(self.app.store.update_fields('stores','missing',{'in_store_access_enabled':False}))


if __name__=='__main__':
    unittest.main()
