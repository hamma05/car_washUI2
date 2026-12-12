from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class LoginRedirectTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='test-user',
            password='test-password',
        )
        self.url = reverse('login')

    def test_external_next_url_redirects_to_home(self):
        response = self.client.post(
            f'{self.url}?next=https://attacker.example',
            {'username': self.user.username, 'password': 'test-password'},
        )

        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)

    def test_local_next_url_is_allowed(self):
        response = self.client.post(
            f'{self.url}?next=/services/',
            {'username': self.user.username, 'password': 'test-password'},
        )

        self.assertRedirects(response, '/services/', fetch_redirect_response=False)