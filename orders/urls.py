from django.urls import path

from .views import *

urlpatterns = [

    path('orders/', OrderCreateView.as_view(), name='order-create'),
    path('orders', OrderCreateView.as_view()),
    path('orders/', OrderHistoryView.as_view(), name='order-history'),
    path('orders', OrderHistoryView.as_view()),
    path('order/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('order/<int:pk>', OrderDetailView.as_view()),
    path('payment/<int:pk>/', PaymentView.as_view(), name='payment'),
    path('payment/<int:pk>', PaymentView.as_view()),
    # path('orders/', ProfileView.as_view(), name='create_order'),

]
