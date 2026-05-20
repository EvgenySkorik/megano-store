from django.urls import path

from .views import *

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='categories-list'),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('product/<int:pk>/reviews/', ReviewCreateView.as_view(), name='product-create-review'),
    path('products/popular/', ProductPopularView.as_view(), name='products-popular'),
    path('products/limited/', ProductLimitedView.as_view(), name='products-limited'),
    path('banners/', ProductBannerView.as_view(), name='products-banners'),
    # path('...', ..., name='...'),
    # path('...', ..., name='...'),


]
