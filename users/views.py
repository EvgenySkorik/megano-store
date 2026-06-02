import json

from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from rest_framework.parsers import JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from basket.models import Basket
from core.models import Image
from users.serializers import SignUpSerializer, SignInSerializer, ProfileSerializer, PasswordSerializer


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

        if serializer.is_valid():
            user = serializer.save()
            login(request, user)
            return Response({'id': user.id, 'email': user.email}, status=200)
        return Response(serializer.errors, status=500)


class SignInView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(tags=['auth'])
    def post(self, request):
        serializer = SignInSerializer(data=parse_request_data(request))

        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            user = authenticate(request, email=email, password=password)
            if user is not None:
                old_key = request.session.session_key
                login(request, user)

                if old_key:
                    guest_basket = Basket.objects.filter(guest_session_key=old_key)
                    for item in guest_basket:
                        existing = Basket.objects.filter(user=user, product=item.product).first()
                        if existing:
                            existing.count += item.count
                            existing.save()
                        else:
                            item.user = user
                            item.guest_session_key = None
                            item.save()
                return Response({'id': user.id, 'email': user.email}, status=200)
            else:
                return Response({'error': 'Неверный email или пароль'}, status=500)

        return Response(serializer.errors, status=500)


class SignOutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['auth'])
    def post(self, request):
        logout(request)
        return Response({'message': 'Вы вышли'}, status=200)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=500)


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            new_password = serializer.validated_data['newPassword']
            request.user.set_password(new_password)
            request.user.save()
            update_session_auth_hash(request, request.user)

            return Response({'message': 'Пароль изменён'}, status=200)
        return Response(serializer.errors, status=500)


class AvatarChangeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.FILES['avatar']:
            avatar = request.FILES['avatar']
            if avatar.size > 2 * 1024 * 1024:
                return Response({'message': 'Файл слишком большой, нужно не более 2Мб'}, status=500)

            img = Image.objects.create(
                src=avatar,
                alt=f'Avatar for {request.user.fullName}',
            )

            request.user.avatar = img
            request.user.save()
            return Response(status=200)
        return Response(status=500)
