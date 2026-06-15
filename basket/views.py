from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from basket.models import Basket
from basket.serializers import BasketCreateSerializer, BasketDeleteSerializer, BasketSerializer
from products.models import Product
from products.serializers import ProductShortSerializer


class BasketView(APIView):
    permission_classes = [AllowAny]

    def _get_basket_data(self, request):
        """Возвращает данные корзины: для гостей из сессии, для пользователей из БД."""
        if request.user.is_authenticated:
            queryset = (
                Basket.objects.filter(user=request.user)
                .select_related('product')
                .prefetch_related('product__images', 'product__tags')
            )
            return [
                {
                    'id': item.product.id,
                    'count': item.count,
                    'product': item.product
                }
                for item in queryset
            ]
        else:
            basket = request.session.get('basket', {})
            result = []
            for product_id, count in basket.items():
                try:
                    product = Product.objects.get(pk=int(product_id))
                    result.append({
                        'id': product.id,
                        'count': count,
                        'product': product
                    })
                except Product.DoesNotExist:
                    pass
            return result

    def _serialize_basket(self, basket_data):
        """Сериализует данные корзины в JSON."""
        result = []
        for item in basket_data:
            product_data = ProductShortSerializer(item['product']).data
            product_data['count'] = item['count']
            product_data['id'] = item['id']
            if not product_data.get('images'):
                product_data['images'] = [{'src': '', 'alt': ''}]
            result.append(product_data)
        return result

    @extend_schema(tags=['basket'])
    def get(self, request):
        data = self._get_basket_data(request)
        return Response(self._serialize_basket(data), status=200)

    @extend_schema(tags=['basket'])
    def post(self, request, *args, **kwargs):
        serializer = BasketCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = str(serializer.validated_data['id'])
        count = serializer.validated_data['count']
        product = get_object_or_404(Product, id=product_id)

        if request.user.is_authenticated:
            basket, created = Basket.objects.get_or_create(
                user=request.user, product=product,
                defaults={'count': count}
            )
            if not created:
                basket.count += count
                basket.save()
        else:
            basket = request.session.get('basket', {})
            basket[product_id] = basket.get(product_id, 0) + count
            request.session['basket'] = basket
            request.session.save()

        data = self._get_basket_data(request)
        return Response(self._serialize_basket(data), status=201)

    @extend_schema(tags=['basket'])
    def delete(self, request):
        serializer = BasketDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = str(serializer.validated_data['id'])
        count = serializer.validated_data['count']

        if request.user.is_authenticated:
            basket_item = Basket.objects.filter(user=request.user, product_id=product_id).first()
            if not basket_item:
                return Response({'error': 'Товар не найден'}, status=404)
            if count >= basket_item.count:
                basket_item.delete()
            else:
                basket_item.count -= count
                basket_item.save()
        else:
            basket = request.session.get('basket', {})
            if product_id in basket:
                basket[product_id] -= count
                if basket[product_id] <= 0:
                    del basket[product_id]
                request.session['basket'] = basket
                request.session.save()
            else:
                return Response({'error': 'Товар не найден'}, status=404)

        data = self._get_basket_data(request)
        return Response(self._serialize_basket(data), status=200)


