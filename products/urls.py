from django.urls import path

from .views import *

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='categories-list'),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('products/popular/', ProductPopularView.as_view(), name='products-popular'),
    # path('...', ..., name='...'),
    # path('...', ..., name='...'),


]
