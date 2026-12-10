import re

import pyotp
from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Profile

PASSWORD = 'Cl4ve-segura-2026!'
NEW_PASSWORD = 'Otra-Cl4ve-2026!'


def enlace_del_correo(message):
    """Devuelve la ruta (/accounts/...) del primer enlace del cuerpo del correo."""
    return re.search(r'https?://testserver(\S+)', message.body).group(1)


class RegisterTests(TestCase):
    def data(self, **extra):
        data = {'username': 'maria', 'email': 'maria@example.com',
                'password1': PASSWORD, 'password2': PASSWORD}
        data.update(extra)
        return data

    def test_register_ok_crea_usuario_inactivo_y_envia_correo(self):
        response = self.client.post(reverse('register'), self.data())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'resgistration/verify_sent.html')
        user = User.objects.get(username='maria')
        self.assertEqual(user.email, 'maria@example.com')
        self.assertFalse(user.is_active)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['maria@example.com'])

    def test_email_is_required(self):
        response = self.client.post(reverse('register'), self.data(email=''))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='maria').exists())

    def test_email_must_be_unique(self):
        User.objects.create_user('otra', 'MARIA@example.com', PASSWORD)
        response = self.client.post(reverse('register'), self.data())
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='maria').exists())

    def test_enlace_activa_la_cuenta(self):
        self.client.post(reverse('register'), self.data())
        response = self.client.get(enlace_del_correo(mail.outbox[0]))
        self.assertRedirects(response, reverse('login') + '?verified')
        self.assertTrue(User.objects.get(username='maria').is_active)

    def test_enlace_invalido(self):
        response = self.client.get(reverse('activate', args=['abc', 'token-falso']))
        self.assertTemplateUsed(response, 'resgistration/verify_fail.html')

    def test_no_puede_entrar_sin_verificar(self):
        self.client.post(reverse('register'), self.data())
        response = self.client.post(reverse('login'), {'username': 'maria', 'password': PASSWORD})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aún no verificada')
        self.assertNotIn('_auth_user_id', self.client.session)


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
        self.assertEqual(mail.outbox[0].to, ['maria@example.com'])

    def test_password_reset_completo_envia_aviso_de_cambio(self):
        self.client.post(reverse('password_reset'), {'email': 'maria@example.com'})
        # Django redirige el enlace del correo a .../set-password/ y ahí se envía el formulario
        response = self.client.get(enlace_del_correo(mail.outbox[0]), follow=True)
        set_password_url = response.redirect_chain[-1][0]
        response = self.client.post(set_password_url, {
            'new_password1': NEW_PASSWORD, 'new_password2': NEW_PASSWORD})
        self.assertRedirects(response, reverse('password_reset_complete'))
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[1].to, ['maria@example.com'])
        self.assertIn('contraseña fue cambiada', mail.outbox[1].subject)

    def test_cambio_de_password_envia_aviso(self):
        self.client.login(username='maria', password=PASSWORD)
        response = self.client.post(reverse('password_change'), {
            'old_password': PASSWORD,
            'new_password1': NEW_PASSWORD, 'new_password2': NEW_PASSWORD})
        self.assertRedirects(response, reverse('password_change_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['maria@example.com'])


class PerfilTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('eva', 'eva@example.com', PASSWORD)
        self.client.login(username='eva', password=PASSWORD)

    def test_guarda_direccion_y_telefono(self):
        response = self.client.post(reverse('profile'), {
            'bio': 'Hola', 'link': '', 'direccion': 'Av. Principal 123',
            'telefono': '+593987654321'})
        self.assertRedirects(response, reverse('profile'))
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.direccion, 'Av. Principal 123')
        self.assertEqual(profile.telefono, '+593987654321')

    def test_telefono_invalido(self):
        response = self.client.post(reverse('profile'), {'telefono': 'abc'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'teléfono válido')
        self.assertEqual(Profile.objects.get(user=self.user).telefono, '')


class AuthenticatorTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('sol', 'sol@example.com', PASSWORD)

    def activar_authenticator(self):
        profile, _ = Profile.objects.get_or_create(user=self.user)
        profile.otp_secret = pyotp.random_base32()
        profile.otp_enabled = True
        profile.save()
        return profile

    def test_activar_authenticator(self):
        self.client.login(username='sol', password=PASSWORD)
        self.assertEqual(self.client.get(reverse('otp_setup')).status_code, 200)
        profile = Profile.objects.get(user=self.user)
        self.assertTrue(profile.otp_secret)
        self.client.post(reverse('otp_setup'), {'code': pyotp.TOTP(profile.otp_secret).now()})
        profile.refresh_from_db()
        self.assertTrue(profile.otp_enabled)

    def test_codigo_incorrecto_no_activa(self):
        self.client.login(username='sol', password=PASSWORD)
        self.client.get(reverse('otp_setup'))
        self.client.post(reverse('otp_setup'), {'code': '000000'})
        self.assertFalse(Profile.objects.get(user=self.user).otp_enabled)

    def test_login_pide_codigo(self):
        profile = self.activar_authenticator()
        response = self.client.post(reverse('login'), {'username': 'sol', 'password': PASSWORD})
        self.assertRedirects(response, reverse('otp_verify'))
        self.assertNotIn('_auth_user_id', self.client.session)
        response = self.client.post(reverse('otp_verify'), {'code': pyotp.TOTP(profile.otp_secret).now()})
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_codigo_incorrecto_en_login(self):
        self.activar_authenticator()
        self.client.post(reverse('login'), {'username': 'sol', 'password': PASSWORD})
        self.client.post(reverse('otp_verify'), {'code': '000000'})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_bloqueo_tras_5_intentos(self):
        self.activar_authenticator()
        self.client.post(reverse('login'), {'username': 'sol', 'password': PASSWORD})
        for _ in range(5):
            response = self.client.post(reverse('otp_verify'), {'code': '000000'})
        self.assertRedirects(response, reverse('login'))
        self.assertNotIn('otp_user_id', self.client.session)
