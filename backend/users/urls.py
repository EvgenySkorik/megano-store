from django.urls import path

from .views import (
    AvatarChangeView,
    PasswordChangeView,
    ProfileView,
    SignInView,
    SignOutView,
    SignUpView,
)

urlpatterns = [
    path('sign-up/', SignUpView.as_view(), name='sign_up'),
    path('sign-in/', SignInView.as_view(), name='sign_in'),
    path('sign-out/', SignOutView.as_view(), name='sign_out'),

    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/password/', PasswordChangeView.as_view(), name='change_password'),
    path('profile/avatar/', AvatarChangeView.as_view(), name='change_avatar'),
]
