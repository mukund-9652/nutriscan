from django.test import TestCase, Client
from django.contrib.auth.models import User


class AuthTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)
        self.user = User.objects.create_user(username='testuser', password='testpass123')

    def test_register(self):
        resp = self.client.post('/api/auth/register/', {
            'username': 'newuser', 'password': 'newpass123'
        }, content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_duplicate(self):
        resp = self.client.post('/api/auth/register/', {
            'username': 'testuser', 'password': 'pass123'
        }, content_type='application/json')
        self.assertIn(resp.status_code, [400, 409])

    def test_login_success(self):
        resp = self.client.post('/api/auth/login/', {
            'username': 'testuser', 'password': 'testpass123'
        }, content_type='application/json')
        self.assertEqual(resp.status_code, 200)

    def test_login_wrong_password(self):
        resp = self.client.post('/api/auth/login/', {
            'username': 'wronguser', 'password': 'wrong'
        }, content_type='application/json')
        self.assertEqual(resp.status_code, 401)

    def test_login_rate_limit(self):
        for _ in range(5):
            self.client.post('/api/auth/login/', {
                'username': 'ratelimituser', 'password': 'wrong'
            }, content_type='application/json')
        resp = self.client.post('/api/auth/login/', {
            'username': 'ratelimituser', 'password': 'wrong'
        }, content_type='application/json')
        self.assertEqual(resp.status_code, 429)

    def test_me_unauthenticated(self):
        resp = self.client.get('/api/auth/me/')
        self.assertIn(resp.status_code, [401, 403])

    def test_me_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        resp = self.client.get('/api/auth/me/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['username'], 'testuser')

    def test_logout(self):
        self.client.login(username='testuser', password='testpass123')
        resp = self.client.post('/api/auth/logout/')
        self.assertEqual(resp.status_code, 200)

    def test_profile_get(self):
        self.client.login(username='testuser', password='testpass123')
        resp = self.client.get('/api/auth/profile/')
        self.assertEqual(resp.status_code, 200)
