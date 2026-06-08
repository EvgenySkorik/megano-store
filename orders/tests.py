from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from basket.models import Basket
from orders.models import Order, OrderItem
from orders.validations import process_payment, validate_payment_number
from products.models import Category, Product
from users.models import User


class PaymentValidationTest(TestCase):
    def test_valid_payment_number(self):
        """Валидация корректного номера оплаты"""
        is_valid, error = validate_payment_number('123456')
        self.assertTrue(is_valid)
        self.assertIsNone(error)

    def test_odd_number_invalid(self):
        """Валидация на чётность"""
        is_valid, error = validate_payment_number('123457')
        self.assertFalse(is_valid)
        self.assertIn('чётным', error)

    def test_too_long_number(self):
        """Валидация на количество символов"""
        is_valid, error = validate_payment_number('123456789')
        self.assertFalse(is_valid)
        self.assertIn('8 цифр', error)

    def test_not_digit(self):
        """Валидация что не число"""
        is_valid, error = validate_payment_number('abc')
        self.assertFalse(is_valid)


class PaymentProcessTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@test.com', username='test', password='123456')
        self.category = Category.objects.create(title='Тестовая')
        self.product = Product.objects.create(category=self.category, title='Товар', price=100, count=10)
        self.order = Order.objects.create(user=self.user, totalCost=100)

    def test_payment_success(self):
        """Тест статуса оплаты"""
        process_payment(self.order, '123456')
        self.assertEqual(self.order.status, 'paid')

    def test_payment_error_ends_with_zero(self):
        """Тест проверки ввода номера карты"""
        process_payment(self.order, '123450')
        self.assertEqual(self.order.status, 'error')
        self.assertIn('заканчивается на 0', self.order.error_text)


class OrderCreationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@test.com', username='test', password='123456')
        self.category = Category.objects.create(title='Тестовая')
        self.product1 = Product.objects.create(category=self.category, title='Товар 1', price=100, count=10)
        self.product2 = Product.objects.create(category=self.category, title='Товар 2', price=200, count=5)

    def test_order_creation(self):
        """Создание заказа с базовыми полями"""
        order = Order.objects.create(user=self.user, totalCost=500)
        self.assertEqual(order.status, 'accepted')
        self.assertEqual(order.user, self.user)

    def test_order_items(self):
        """Проверка количества товаров в заказе"""
        order = Order.objects.create(user=self.user, totalCost=500)
        OrderItem.objects.create(order=order, product=self.product1, count=2, price=100)
        OrderItem.objects.create(order=order, product=self.product2, count=1, price=200)

        self.assertEqual(order.products.count(), 2)
        self.assertEqual(order.products.first().count, 2)

    def test_total_cost_calculation(self):
        """Проверка общей стоимости в заказе"""
        order = Order.objects.create(user=self.user, totalCost=0)
        OrderItem.objects.create(order=order, product=self.product1, count=2, price=100)
        OrderItem.objects.create(order=order, product=self.product2, count=1, price=200)

        total = sum(item.price * item.count for item in order.products.all())
        self.assertEqual(total, 400)


class OrderAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@test.com', username='test', password='123456')
        self.category = Category.objects.create(title='Тестовая')
        self.product = Product.objects.create(category=self.category, title='Товар', price=100, count=10)
        self.order = Order.objects.create(user=self.user, totalCost=300, fullName='Тест', email='test@test.com',
                                          phone='12345', city='Москва', address='ул. Тестовая')
        OrderItem.objects.create(order=self.order, product=self.product, count=3, price=100)

    def test_order_detail_authenticated(self):
        """Детали заказа для авторизованного"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/order/{self.order.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['totalCost'], '300.00')
        self.assertEqual(len(response.data['products']), 1)

    def test_order_detail_unauthenticated(self):
        """Детали заказа для гостя"""
        response = self.client.get(f'/api/order/{self.order.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_order_list_authenticated(self):
        """История заказов для авторизованного"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_order_list_unauthenticated(self):
        """История заказов для гостя — должен вернуть 401"""
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_create_from_basket(self):
        """Создание заказа из корзины"""
        self.client.force_authenticate(user=self.user)
        Basket.objects.create(user=self.user, product=self.product, count=2)

        response = self.client.post('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('orderId', response.data)

        self.assertEqual(Basket.objects.filter(user=self.user).count(), 0)

    def test_order_create_insufficient_stock(self):
        """Создание заказа при недостаточном количестве товара"""
        self.client.force_authenticate(user=self.user)
        Basket.objects.create(user=self.user, product=self.product, count=999)

        response = self.client.post('/api/orders/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_confirm(self):
        """Подтверждение заказа с адресом и доставкой"""
        self.client.force_authenticate(user=self.user)
        data = {
            'fullName': 'Иван',
            'email': 'ivan@test.com',
            'phone': '+7999',
            'city': 'Москва',
            'address': 'ул. Пушкина',
            'deliveryType': 'express',
            'paymentType': 'online'
        }
        response = self.client.post(f'/api/order/{self.order.pk}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('orderId', response.data)
