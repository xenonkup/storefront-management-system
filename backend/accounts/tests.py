from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User


class RegistrationTests(APITestCase):
    def test_register_buyer(self):
        response = self.client.post(reverse('register'), {
            'username': 'alice',
            'email': 'alice@example.com',
            'password': 'str0ng-pass-123',
            'role': 'buyer',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username='alice')
        self.assertTrue(user.is_buyer)
        self.assertNotIn('password', response.data)

    def test_register_seller(self):
        response = self.client.post(reverse('register'), {
            'username': 'bob',
            'email': 'bob@example.com',
            'password': 'str0ng-pass-123',
            'role': 'seller',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.get(username='bob').is_seller)

    def test_register_rejects_invalid_role(self):
        response = self.client.post(reverse('register'), {
            'username': 'eve',
            'email': 'eve@example.com',
            'password': 'str0ng-pass-123',
            'role': 'admin',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_rejects_weak_password(self):
        response = self.client.post(reverse('register'), {
            'username': 'weak',
            'email': 'weak@example.com',
            'password': '123',
            'role': 'buyer',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        User.objects.create_user(
            username='alice', password='str0ng-pass-123', role='buyer'
        )

    def test_login_returns_jwt_pair(self):
        response = self.client.post(reverse('login'), {
            'username': 'alice',
            'password': 'str0ng-pass-123',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_rejects_wrong_password(self):
        response = self.client.post(reverse('login'), {
            'username': 'alice',
            'password': 'wrong',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_requires_auth(self):
        response = self.client.get(reverse('me'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_role(self):
        login = self.client.post(reverse('login'), {
            'username': 'alice',
            'password': 'str0ng-pass-123',
        })
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login.data['access']}"
        )
        response = self.client.get(reverse('me'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['role'], 'buyer')
