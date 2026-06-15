import json

from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from basket.models import Basket
from core.models import Image
from products.models import Product
from users.serializers import PasswordSerializer, ProfileSerializer, SignInSerializer, SignUpSerializer


def parse_request_data(request):
    """Парсит данные из запроса независимо от формата."""
    if request.content_type == 'application/json':
        return request.data
    if request.data:
        first_key = list(request.data.keys())[0]
        try:
            return json.loads(first_key)
        except (json.JSONDecodeError, TypeError):
            pass
    return request.data


class SignUpView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(tags=['auth'])
    def post(self, request):
        data = parse_request_data(request)
        serializer = SignUpSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request, user)
        return Response({'id': user.id, 'email': user.email}, status=200)


class SignInView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(tags=['auth'])
    def post(self, request):
        serializer = SignInSerializer(data=parse_request_data(request))
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        user = authenticate(request, email=email, password=password)

        if user is None:
            return Response({'error': 'Неверный email или пароль'}, status=500)

        session_basket = request.session.get('basket', {})

        login(request, user)

        if session_basket:
            for product_id, count in session_basket.items():
                try:
                    product = Product.objects.get(pk=int(product_id))
                    existing = Basket.objects.filter(user=user, product=product).first()
                    if existing:
                        existing.count += count
                        existing.save()
                    else:
                        Basket.objects.create(user=user, product=product, count=count)
                except Product.DoesNotExist:
                    pass

            request.session['basket'] = {}
            request.session.save()

        return Response({'id': user.id, 'email': user.email}, status=200)


class SignOutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['auth'])
    def post(self, request):
        logout(request)
        return Response(status=200)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['profile'])
    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data)

    @extend_schema(tags=['profile'])
    def post(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['profile'])
    def post(self, request):
        serializer = PasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        new_password = serializer.validated_data['newPassword']
        request.user.set_password(new_password)
        request.user.save()
        update_session_auth_hash(request, request.user)
        return Response(status=200)


class AvatarChangeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['profile'])
    def post(self, request):
        if 'avatar' not in request.FILES:
            return Response({'error': 'Файл не найден'}, status=400)

        avatar = request.FILES['avatar']
        if avatar.size > 2 * 1024 * 1024:
            return Response({'error': 'Файл слишком большой, максимум 2Мб'}, status=400)

        if request.user.avatar:
            old_image = request.user.avatar
            request.user.avatar = None
            request.user.save()
            old_image.src.delete(save=False)
            old_image.delete()

        img = Image.objects.create(
            src=avatar,
            alt=f'Avatar for {request.user.fullName}',
        )
        request.user.avatar = img
        request.user.save()
        return Response(status=200)
