from django.urls import path

from .views import (
    CatalogView,
    CategoryListView,
    ProductBannerView,
    ProductDetailView,
    ProductLimitedView,
    ProductPopularView,
    ReviewCreateView,
    SaleListView,
    TagsView,
)

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='categories-list'),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('product/<int:pk>/reviews/', ReviewCreateView.as_view(), name='product-create-review'),
    path('products/popular/', ProductPopularView.as_view(), name='products-popular'),
    path('products/limited/', ProductLimitedView.as_view(), name='products-limited'),
    path('banners/', ProductBannerView.as_view(), name='products-banners'),
    path('catalog/', CatalogView.as_view(), name='catalog'),
    path('tags/', TagsView.as_view(), name='tags'),
    path('sales/', SaleListView.as_view(), name='sales'),
]
