from django.urls import path

from .views import *

urlpatterns = [

    path('orders/', OrderListView.as_view(), name='orders'),
    path('orders', OrderListView.as_view()),
    path('order/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('order/<int:pk>', OrderDetailView.as_view()),
    path('payment/<int:pk>/', PaymentView.as_view(), name='payment'),
    path('payment/<int:pk>', PaymentView.as_view()),
    # path('orders/', ProfileView.as_view(), name='create_order'),

]
