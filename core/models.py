from django.db import models


# def image_upload_path(instance, filename):
#     """
#     Раскладывает картинки по папкам в зависимости от того,
#     кто на них ссылается.
#     """
#     if hasattr(instance, 'avatar') and instance.avatar.exists():
#         return f'avatars/{instance.avatar.first().id}/{filename}'
#
#     return f'other/{filename}'


class Image(models.Model):
    src = models.ImageField(upload_to='images/')
    alt = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'
