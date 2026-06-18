from django.contrib.auth.models import AbstractUser
from django.db import models

from products.models import Image


class User(AbstractUser):
    fullName = models.CharField(max_length=200, blank=True)
    email = models.EmailField(unique=True, db_index=True)
    phone = models.CharField(max_length=20, blank=True, null=True, unique=True)
    avatar = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name='Аватар'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email


