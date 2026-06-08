from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class AuthTests(APITestCase):
    def setUp(self):
        self.user_data = {
            'name': 'Test User',
            'username': 'test@test.com',
            'password': '12345678'
        }

    def test_sign_up(self):
        """Регистрация нового пользователя"""
        response = self.client.post('/api/sign-up/', self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(User.objects.filter(email='test@test.com').exists())

    def test_sign_in(self):
        """Вход зарегистрированного пользователя"""
        User.objects.create_user(email='test@test.com', username='test@test.com', password='12345678')
        response = self.client.post('/api/sign-in/', {
            'username': 'test@test.com',
            'password': '12345678'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_sign_in_wrong_password(self):
        """Вход с неверным паролем"""
        User.objects.create_user(email='test@test.com', username='test@test.com', password='12345678')
        response = self.client.post('/api/sign-in/', {
            'username': 'test@test.com',
            'password': 'wrong'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    def test_profile_authenticated(self):
        """Профиль авторизованного пользователя"""
        user = User.objects.create_user(email='test@test.com', username='test@test.com', password='12345678')
        self.client.force_authenticate(user=user)
        response = self.client.get('/api/profile/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'test@test.com')

    def test_profile_unauthenticated(self):
        """Профиль без авторизации"""
        response = self.client.get('/api/profile/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
