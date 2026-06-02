from drf_spectacular.utils import extend_schema
from rest_framework.generics import RetrieveAPIView, get_object_or_404, ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from basket.models import Basket
from orders.models import Order, OrderItem
from orders.serializers import OrderCreateSerializer, OrderDetailSerializer
from orders.validations import validate_payment_number, process_payment


class OrderListView(APIView):
    permission_classes = [AllowAny]

    def _get_basket_queryset(self, request):
        if request.user.is_authenticated:
            return Basket.objects.filter(user=request.user)
        else:
            key = request.session.session_key
            if not key:
                request.session.create()
                key = request.session.session_key
            return Basket.objects.filter(guest_session_key=key)

    @extend_schema(tags=['order'])
    def get(self, request):
        if not request.user.is_authenticated:
            return Response({'error': 'Требуется авторизация'}, status=401)
        orders = Order.objects.filter(user=request.user).prefetch_related('products__product').order_by('-createdAt')
        serializer = OrderDetailSerializer(orders, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['order'])
    def post(self, request):
        basket_items = self._get_basket_queryset(request)

        for item in basket_items:
            if item.count > item.product.count:
                return Response(
                    {'error': f'Товара {item.product.title} недостаточно. Доступно: {item.product.count}'},
                    status=400
                )

        total = sum(item.product.price * item.count for item in basket_items)
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            totalCost=total
        )

        for item in basket_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                count=item.count,
                price=item.product.price
            )
            item.product.count -= item.count
            item.product.save()

        basket_items.delete()
        return Response({'orderId': order.id}, status=200)


class OrderDetailView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(tags=['order'])
    def get(self, request, pk):
        order = get_object_or_404(
            Order.objects.prefetch_related('products__product'),
            pk=pk
        )
        serializer = OrderDetailSerializer(order)
        return Response(serializer.data)

    @extend_schema(tags=['order'])
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)

        for field in ['fullName', 'email', 'phone', 'deliveryType', 'paymentType',
                      'totalCost', 'city', 'address', 'comment', 'status']:
            if field in request.data:
                setattr(order, field, request.data[field])

        order.save()

        return Response({'orderId': order.id}, status=200)



class PaymentView(APIView):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        number = request.data.get('number', '')

        is_valid, error = validate_payment_number(number)
        if not is_valid:
            return Response({'error': error}, status=400)

        process_payment(order, number)

        return Response({'orderId': order.id, 'status': order.status}, status=200)

