from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from basket.models import Basket
from basket.serializers import BasketCreateSerializer, BasketDeleteSerializer, BasketSerializer
from products.models import Product


class BasketView(APIView):
    permission_classes = [AllowAny]

    def _get_queryset(self, request):
        if request.user.is_authenticated:
            return (
                Basket.objects.filter(user=request.user)
                .select_related('product')
                .prefetch_related('product__images', 'product__tags')
            )
        else:
            key = request.session.session_key
            if not key:
                request.session.create()
                key = request.session.session_key
            return (
                Basket.objects.filter(guest_session_key=key)
                .select_related('product')
                .prefetch_related('product__images', 'product__tags')
            )

    @extend_schema(tags=['basket'])
    def get(self, request):
        queryset = self._get_queryset(request)
        serializer = BasketSerializer(queryset, many=True)
        return Response(serializer.data, status=200)

    @extend_schema(tags=['basket'])
    def post(self, request, *args, **kwargs):
        serializer = BasketCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id, count = serializer.validated_data['id'], serializer.validated_data['count']

        product = get_object_or_404(Product, id=product_id)

        if request.user.is_authenticated:
            filter_data = {'user': request.user, 'product': product}
        else:
            key = request.session.session_key
            if not key:
                request.session.create()
                key = request.session.session_key
            filter_data = {'guest_session_key': key, 'product': product}

        basket, created = Basket.objects.get_or_create(defaults={'count': count}, **filter_data)

        if not created:
            basket.count += count
            basket.save()

        if not request.user.is_authenticated:
            request.session.save()

        queryset = self._get_queryset(request)
        serializer = BasketSerializer(queryset, many=True)
        return Response(serializer.data, status=201)

    @extend_schema(tags=['basket'])
    def delete(self, request, *args, **kwargs):
        serializer = BasketDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id, count = serializer.validated_data['id'], serializer.validated_data['count']

        if request.user.is_authenticated:
            basket_item = Basket.objects.filter(user=request.user, product_id=product_id).first()
        else:
            key = request.session.session_key or ''
            basket_item = Basket.objects.filter(guest_session_key=key, product_id=product_id).first()

        if not basket_item:
            return Response({'error': 'Товар не найден'}, status=404)

        if count >= basket_item.count:
            basket_item.delete()
        else:
            basket_item.count -= count
            basket_item.save()

        queryset = self._get_queryset(request)
        serializer = BasketSerializer(queryset, many=True)
        return Response(serializer.data, status=200)


