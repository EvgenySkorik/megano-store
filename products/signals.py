from django.db.models.signals import pre_delete
from django.dispatch import receiver

from .models import Product, Category


@receiver(pre_delete, sender=Product)
def delete_unused_product_images(sender, instance, **kwargs):
    """Удаляет картинки товара, которые больше нигде не используются."""
    images = list(instance.images.all())
    for image in images:
        if not image.product_images.exclude(pk=instance.pk).exists():
            image.src.delete(save=False)
            image.delete()


@receiver(pre_delete, sender=Category)
def delete_category_image(sender, instance, **kwargs):
    """Удаляет картинку категории при её удалении."""
    if instance.image:
        instance.image.src.delete(save=False)
        instance.image.delete()
