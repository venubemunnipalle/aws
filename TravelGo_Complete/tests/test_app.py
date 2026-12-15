import os, tempfile, unittest
from app import create_app

class TravelGoTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.NamedTemporaryFile(delete=False); self.tmp.close()
        os.environ['DATABASE_PATH']=self.tmp.name
        os.environ['FLASK_SECRET_KEY']='test-secret-key'
        self.app=create_app(); self.app.config['TESTING']=True
        self.client=self.app.test_client()
    def tearDown(self):
        try: os.unlink(self.tmp.name)
        except OSError: pass
    def test_health(self):
        self.assertEqual(self.client.get('/api/health').status_code,200)
    def test_search_services(self):
        for s in ('flight','bus','train','hotel'):
            r=self.client.get('/api/search/'+s); self.assertEqual(r.status_code,200); self.assertTrue(r.json['results'])
    def test_booking_requires_login(self):
        r=self.client.post('/api/bookings',json={'service':'flight','title':'Test','amount':100})
        self.assertEqual(r.status_code,401)
    def test_register_booking_and_cancel(self):
        r=self.client.post('/api/register',json={'name':'Test User','email':'test@example.com','password':'password123'})
        self.assertEqual(r.status_code,200)
        b=self.client.post('/api/bookings',json={'service':'bus','title':'VRL test','amount':1200,'travel_date':'2026-12-20'})
        self.assertEqual(b.status_code,200); bid=b.json['booking']['id']
        self.assertEqual(self.client.post(f'/api/bookings/{bid}/cancel').status_code,200)
        self.assertEqual(self.client.get('/api/bookings').json['bookings'][0]['status'],'Cancelled')

if __name__=='__main__': unittest.main()
