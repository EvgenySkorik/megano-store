from rest_framework import serializers

from basket.models import Basket
from products.serializers import ProductShortSerializer


class BasketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Basket
        fields = ['id', 'product', 'count']

    def to_representation(self, instance):
        data = ProductShortSerializer(instance.product).data
        data['count'] = instance.count
        data['id'] = instance.product.id

        if not data.get('images'):
            data['images'] = [{'src': '', 'alt': ''}]
        return data

class BasketCreateSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField()
    class Meta:
        model = Basket
        fields = ['id', 'count']

class BasketDeleteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField()
    class Meta:
        model = Basket
        fields = ['id', 'count']
