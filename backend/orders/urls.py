from django.urls import path

from .views import OrderDetailView, OrderListView, PaymentView

urlpatterns = [
    path('orders/', OrderListView.as_view(), name='orders'),
    path('order/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('payment/<int:pk>/', PaymentView.as_view(), name='payment'),
]
