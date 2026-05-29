from rest_framework import serializers

from orders.models import Order, OrderItem
from users.serializers import ImageSerializer



class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['product', 'count', 'price']


class OrderCreateSerializer(serializers.ModelSerializer):
    products = serializers.ListField(child=serializers.DictField())
    class Meta:
        model = Order
        fields = [
            'fullName', 'email', 'phone',
            'deliveryType', 'paymentType',
            'totalCost', 'city', 'address', 'comment',
            'products'
        ]


class OrderDetailSerializer(serializers.ModelSerializer):
    products = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'