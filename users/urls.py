from django.urls import path

from .views import *

urlpatterns = [
    path('sign-up/', sign_up),
    path('sign-in/', sign_in),
    path('sign-out/', sign_out),
]