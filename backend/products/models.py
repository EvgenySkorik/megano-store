from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Image(models.Model):
    src = models.ImageField(upload_to='images/')
    alt = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'


class Category(models.Model):
    title = models.CharField(max_length=100)
    image = models.ForeignKey(
        Image,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='category_image',
    )
    parent = models.ForeignKey(
        'Category',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories',
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.title[:50] if len(self.title) > 50 else self.title


class Tag(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='tags')

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='Категория')
    price = models.DecimalField(decimal_places=2, max_digits=20, verbose_name='Цена')
    count = models.PositiveIntegerField(default=0, verbose_name='Имеющееся количество')
    date = models.DateTimeField(auto_now_add=True, verbose_name='Дата')
    title = models.CharField(max_length=100, verbose_name='Наименование')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    fullDescription = models.TextField(blank=True, null=True, verbose_name='Подробное описание')
    freeDelivery = models.BooleanField(default=False, verbose_name='Бесплатная доставка')
    images = models.ManyToManyField(Image, blank=True, related_name='product_images', verbose_name='Изображения')
    tags = models.ManyToManyField(Tag, blank=True, related_name='product_tags', verbose_name='Теги')
    is_limited = models.BooleanField(default=False, db_index=True, verbose_name='Лимитированная')
    sort_index = models.PositiveIntegerField(default=0, db_index=True, verbose_name='Индекс сортировки')
    purchase_count = models.PositiveIntegerField(default=0, verbose_name='Количество покупок')
    is_banner = models.BooleanField(default=False, db_index=True, verbose_name='Баннер')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return self.title


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    author = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    text = models.TextField()
    rate = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-date']

    def __str__(self):
        return f'{self.author} - {self.product.title} - {self.date}'


class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales')
    salePrice = models.DecimalField(max_digits=20, decimal_places=2, verbose_name='Цена со скидкой')
    dateFrom = models.DateField(verbose_name='Дата начала')
    dateTo = models.DateField(verbose_name='Дата окончания')

    class Meta:
        verbose_name = 'Скидка'
        verbose_name_plural = 'Скидки'
        ordering = ['-dateFrom']
