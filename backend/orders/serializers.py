from rest_framework import serializers

from orders.models import Order, OrderItem
from users.serializers import ImageSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='product.id')
    category = serializers.IntegerField(source='product.category_id')
    title = serializers.CharField(source='product.title')
    description = serializers.CharField(source='product.description')
    images = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'category', 'title', 'description', 'price', 'count', 'images']

    def get_images(self, obj):
        return ImageSerializer(obj.product.images.all(), many=True).data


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
