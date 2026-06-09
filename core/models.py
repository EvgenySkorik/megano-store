from django.db import models


class Image(models.Model):
    src = models.ImageField(upload_to='images/')
    alt = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'
