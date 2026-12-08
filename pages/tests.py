from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Page


class PageAccessTests(TestCase):
    def setUp(self):
        self.page = Page.objects.create(title='Prueba', content='<p>Contenido</p>')
        self.staff = User.objects.create_user('staff', 'staff@example.com', 'Cl4ve-segura-2026!', is_staff=True)
        self.user = User.objects.create_user('normal', 'normal@example.com', 'Cl4ve-segura-2026!')
        self.protected = [
            reverse('page_create'),
            reverse('page_update', args=[self.page.id]),
            reverse('page_delete', args=[self.page.id]),
        ]

    def test_list_and_detail_are_public(self):
        self.assertEqual(self.client.get(reverse('pages')).status_code, 200)
        url = reverse('page', args=[self.page.id, 'prueba'])
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_anonymous_is_redirected_to_login(self):
        for url in self.protected:
            self.assertEqual(self.client.get(url).status_code, 302, url)

    def test_non_staff_gets_403(self):
        self.client.login(username='normal', password='Cl4ve-segura-2026!')
        for url in self.protected:
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_staff_can_create_update_and_delete(self):
        self.client.login(username='staff', password='Cl4ve-segura-2026!')
        for url in self.protected:
            self.assertEqual(self.client.get(url).status_code, 200, url)

        response = self.client.post(reverse('page_create'),
                                    {'title': 'Nueva', 'content': '<p>Hola</p>', 'order': 1})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Page.objects.count(), 2)

        self.client.post(reverse('page_update', args=[self.page.id]),
                         {'title': 'Editada', 'content': '<p>x</p>', 'order': 0})
        self.page.refresh_from_db()
        self.assertEqual(self.page.title, 'Editada')

        self.client.post(reverse('page_delete', args=[self.page.id]))
        self.assertFalse(Page.objects.filter(pk=self.page.id).exists())
