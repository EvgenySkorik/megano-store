from django.urls import path

from .views import *

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='categories-list'),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    # path('...', ..., name='...'),
    # path('...', ..., name='...'),


]
