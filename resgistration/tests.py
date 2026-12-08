from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Profile

PASSWORD = 'Cl4ve-segura-2026!'


class RegisterTests(TestCase):
    def data(self, **extra):
        data = {'username': 'maria', 'email': 'maria@example.com',
                'password1': PASSWORD, 'password2': PASSWORD}
        data.update(extra)
        return data

    def test_register_ok(self):
        response = self.client.post(reverse('register'), self.data())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.get(username='maria').email, 'maria@example.com')

    def test_email_is_required(self):
        response = self.client.post(reverse('register'), self.data(email=''))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='maria').exists())

    def test_email_must_be_unique(self):
        User.objects.create_user('otra', 'MARIA@example.com', PASSWORD)
        response = self.client.post(reverse('register'), self.data())
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='maria').exists())


class AuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('maria', 'maria@example.com', PASSWORD)

    def test_login_and_logout(self):
        response = self.client.post(reverse('login'), {'username': 'maria', 'password': PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_requires_login_and_creates_profile(self):
        self.assertEqual(self.client.get(reverse('profile')).status_code, 302)
        self.client.login(username='maria', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('profile')).status_code, 200)
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_password_reset_sends_email(self):
        response = self.client.post(reverse('password_reset'), {'email': 'maria@example.com'})
        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
