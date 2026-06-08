from django.db import models

from products.models import Product
from users.models import User


class Basket(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, blank=True,
        related_name='basket', verbose_name='Авторизованный пользователь'
    )
    guest_session_key = models.CharField(max_length=40, null=True, blank=True, verbose_name='Ключ сессии Гостя')
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, null=True, blank=True,
        related_name='basket_items', verbose_name='Товар'
    )
    count = models.PositiveIntegerField(default=1, verbose_name='Количество')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Корзина'
        verbose_name_plural = 'Корзины'
        constraints = [
            # Один товар на пользователя/сессию — только одна запись
            models.UniqueConstraint(fields=['user', 'product'], name='unique_user_product'),
            models.UniqueConstraint(fields=['guest_session_key', 'product'], name='unique_guest_product'),
        ]

    def __str__(self):
        return f'{self.product.title} x{self.count}'
