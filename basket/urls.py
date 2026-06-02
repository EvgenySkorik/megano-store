from django.urls import path

from .views import *

urlpatterns = [
    path('basket/', BasketView.as_view(), name='basket'),
    # path('basket', BasketView.as_view(), name='basket'),
    # path('products/popular/', ProductPopularView.as_view(), name='products-popular'),
    # path('products/limited/', ProductLimitedView.as_view(), name='products-limited'),
    # path('banners/', ProductBannerView.as_view(), name='products-banners'),
    # path('...', ..., name='...'),
    # path('...', ..., name='...'),


]
