from django.urls import path

from .views import *

urlpatterns = [
    path('sign-up/', SignUpView.as_view(), name='sign_up'),
    path('sign-up', SignUpView.as_view(), name='sign_up'),
    path('sign-in/', SignInView.as_view(), name='sign_in'),
    path('sign-in', SignInView.as_view(), name='sign_in'),
    path('sign-out/', SignOutView.as_view(), name='sign_out'),
    path('sign-out', SignOutView.as_view(), name='sign_out'),

    path('profile/', ProfileView.as_view(), name='profile'),
]
