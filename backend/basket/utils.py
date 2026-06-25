from products.models import Product

from .models import Basket


def merge_basket_on_login(session_basket, user):
    """Переносит корзину из сессии в БД при авторизации."""
    if not session_basket:
        return

    for product_id, count in session_basket.items():
        try:
            product = Product.objects.get(pk=int(product_id))
            existing = Basket.objects.filter(user=user, product=product).first()
            if existing:
                existing.count += count
                existing.save()
            else:
                Basket.objects.create(user=user, product=product, count=count)
        except Product.DoesNotExist:
            pass
