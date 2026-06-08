from rest_framework import status
from rest_framework.test import APITestCase

from basket.models import Basket
from products.models import Category, Product
from users.models import User


class BasketTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@test.com', username='test', password='12345678')
        self.category = Category.objects.create(title='Тестовая')
        self.product = Product.objects.create(category=self.category, title='Товар', price=100, count=10)

    def test_basket_list_empty(self):
        """Пустая корзина"""
        response = self.client.get('/api/basket/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_add_to_basket_authenticated(self):
        """Добавление в корзину авторизованным"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/basket/', {'id': self.product.pk, 'count': 2}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['count'], 2)

    def test_add_to_basket_unauthenticated(self):
        """Добавление в корзину гостем"""
        response = self.client.post('/api/basket/', {'id': self.product.pk, 'count': 3}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_basket_update_count(self):
        """Обновление количества в корзине"""
        self.client.force_authenticate(user=self.user)
        self.client.post('/api/basket/', {'id': self.product.pk, 'count': 2}, format='json')
        response = self.client.post('/api/basket/', {'id': self.product.pk, 'count': 3}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data[0]['count'], 5)

    def test_delete_from_basket(self):
        """Удаление из корзины"""
        self.client.force_authenticate(user=self.user)
        self.client.post('/api/basket/', {'id': self.product.pk, 'count': 5}, format='json')
        response = self.client.delete('/api/basket/', {'id': self.product.pk, 'count': 2}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['count'], 3)

    def test_delete_all_from_basket(self):
        """Полное удаление товара из корзины"""
        self.client.force_authenticate(user=self.user)
        self.client.post('/api/basket/', {'id': self.product.pk, 'count': 3}, format='json')
        response = self.client.delete('/api/basket/', {'id': self.product.pk, 'count': 10}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_basket_model_unique_product(self):
        """Модель: один товар не может быть дважды в корзине пользователя"""
        Basket.objects.create(user=self.user, product=self.product, count=2)
        # get_or_create должен найти существующий, а не создать дубликат
        basket, created = Basket.objects.get_or_create(
            user=self.user, product=self.product,
            defaults={'count': 3}
        )
        self.assertFalse(created)
        self.assertEqual(basket.count, 2)  # Старое значение

    def test_guest_basket_session_key(self):
        """Модель: корзина гостя с session_key"""
        basket = Basket.objects.create(guest_session_key='abc123', product=self.product, count=1)
        self.assertIsNone(basket.user)
        self.assertEqual(basket.guest_session_key, 'abc123')
