from django.db import models

from products.models import Product
from users.models import User



class Order(models.Model):
    class DeliveryType(models.TextChoices):
        FREE = 'free', 'Обычная доставка'
        EXPRESS = 'express', 'Экспресс-доставка'

    class PaymentType(models.TextChoices):
        ONLINE = 'online', 'Онлайн картой'
        RANDOM = 'random', 'Онлайн со случайного счёта'

    class Status(models.TextChoices):
        ACCEPTED = 'accepted', 'Принят'
        PAID = 'paid', 'Оплачен'
        ERROR = 'error', 'Ошибка оплаты'

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    fullName = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    deliveryType = models.CharField(max_length=10, choices=DeliveryType.choices, default=DeliveryType.FREE)
    paymentType = models.CharField(max_length=10, choices=PaymentType.choices, default=PaymentType.ONLINE)
    totalCost = models.DecimalField(max_digits=20, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACCEPTED)
    city = models.CharField(max_length=255)
    address = models.TextField()
    comment = models.TextField(blank=True)
    error_text = models.TextField(blank=True)
    createdAt = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-createdAt']

    def __str__(self):
        return f'Заказ №{self.pk} - {self.fullName}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='products')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    count = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=20, decimal_places=2)

    class Meta:
        verbose_name = 'Товар в заказе'
        verbose_name_plural = 'Товары в заказе'

    def __str__(self):
        if self.product:
            return f'{self.product.title} x{self.count}'
        return f'Товар удалён x{self.count}'


