import json

from django.contrib.auth import authenticate, login, logout
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from users.serializers import SignUpSerializer, SignInSerializer, ProfileSerializer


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
    def post(self, request):
        data = parse_request_data(request)
        serializer = SignUpSerializer(data=data)

        if serializer.is_valid():
            user = serializer.save()
            return Response({'id': user.id, 'email': user.email}, status=200)
        return Response(serializer.errors, status=500)


class SignInView(APIView):
    def post(self, request):
        data = parse_request_data(request)
        serializer = SignInSerializer(data=data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                return Response({'id': user.id, 'email': user.email}, status=200)
            else:
                return Response({'error': 'Неверный email или пароль'}, status=500)

        return Response(serializer.errors, status=500)


class SignOutView(APIView):
    def post(self, request):
        logout(request)
        return Response({'message': 'Вы вышли'}, status=200)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data)

    def post(self, request):
        print(request.data)
        serializer = ProfileSerializer(request.user, data=request.data)
        return {'ok': True, 'data': serializer.data}


