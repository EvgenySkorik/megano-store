from rest_framework.test import APITestCase
from rest_framework import status
from users.models import User
from products.models import Category, Product, Tag, Image, Review, Sale


class CatalogTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(title='Спорткары')
        self.subcategory = Category.objects.create(title='Макларен', parent=self.category)
        self.tag = Tag.objects.create(name='Гоночные', category=self.category)
        self.product = Product.objects.create(
            category=self.subcategory,
            title='Макларен Ф1',
            price=4950,
            count=10,
            description='Очень быстрая',
            is_limited=True,
            is_banner=True,
            sort_index=100
        )
        self.product.tags.add(self.tag)

    def test_categories_list(self):
        """Список категорий"""
        response = self.client.get('/api/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Спорткары')
        self.assertEqual(len(response.data[0]['subcategories']), 1)

    def test_product_detail(self):
        """Детальная страница товара"""
        response = self.client.get(f'/api/product/{self.product.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Макларен Ф1')
        self.assertEqual(response.data['price'], '4950.00')

    def test_product_detail_404(self):
        """Несуществующий товар"""
        response = self.client.get('/api/product/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_popular_products(self):
        """Популярные товары"""
        response = self.client.get('/api/products/popular/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 0)

    def test_limited_products(self):
        """Лимитированные товары"""
        response = self.client.get('/api/products/limited/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(len(response.data) > 0)

    def test_banners(self):
        """Баннеры"""
        response = self.client.get('/api/banners/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_tags_list(self):
        """Список тегов"""
        response = self.client.get('/api/tags/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Гоночные')

    def test_tags_by_category(self):
        """Теги по категории"""
        response = self.client.get(f'/api/tags/?category={self.category.pk}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_catalog_filter(self):
        """Каталог с фильтром"""
        response = self.client.get('/api/catalog/?filter[name]=Макларен')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['items']), 1)

    def test_catalog_price_filter(self):
        """Каталог с фильтром по цене"""
        response = self.client.get('/api/catalog/?filter[minPrice]=4000&filter[maxPrice]=5000')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['items']), 1)

    def test_catalog_sorting(self):
        """Каталог с сортировкой"""
        response = self.client.get('/api/catalog/?sort=price&sortType=asc')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ReviewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@test.com', username='test', password='12345678')
        self.category = Category.objects.create(title='Тестовая')
        self.product = Product.objects.create(category=self.category, title='Товар', price=100, count=10)

    def test_create_review_authenticated(self):
        """Создание отзыва авторизованным"""
        self.client.force_authenticate(user=self.user)
        data = {'author': '', 'email': '', 'text': 'Отличный товар!', 'rate': 5}
        response = self.client.post(f'/api/product/{self.product.pk}/reviews/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['author'], 'test@test.com')

    def test_create_review_unauthenticated(self):
        """Создание отзыва гостем"""
        data = {'author': 'Гость', 'email': 'guest@test.com', 'text': 'Норм', 'rate': 4}
        response = self.client.post(f'/api/product/{self.product.pk}/reviews/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['author'], 'Гость')

    def test_review_in_product_detail(self):
        """Отзывы в детальной странице товара"""
        Review.objects.create(product=self.product, author='Тест', email='t@t.com', text='Отзыв', rate=5)
        response = self.client.get(f'/api/product/{self.product.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['reviews']), 1)
        self.assertEqual(response.data['rating'], 5.0)


class SaleTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(title='Тестовая')
        self.product = Product.objects.create(category=self.category, title='Товар со скидкой', price=1000, count=5)
        from datetime import date, timedelta
        Sale.objects.create(
            product=self.product,
            salePrice=800,
            dateFrom=date.today() - timedelta(days=1),
            dateTo=date.today() + timedelta(days=1)
        )

    def test_sales_list(self):
        """Список товаров со скидками"""
        response = self.client.get('/api/sales/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['items']), 1)
        self.assertEqual(response.data['items'][0]['salePrice'], '800.00')
        self.assertEqual(response.data['items'][0]['price'], '1000.00')

    def test_sales_empty_when_expired(self):
        """Просроченные скидки не показываются"""
        from datetime import date, timedelta
        Sale.objects.all().update(
            dateFrom=date.today() - timedelta(days=10),
            dateTo=date.today() - timedelta(days=1)
        )
        response = self.client.get('/api/sales/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['items']), 0)