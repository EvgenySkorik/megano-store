from rest_framework import serializers

from basket.models import Basket
from products.serializers import ProductPopularSerializer


class BasketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Basket
        fields = ['id', 'product', 'count']

    def to_representation(self, instance):
        data = ProductPopularSerializer(instance.product).data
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

# class TagSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Tag
#         fields = ['id', 'name']
#
# class ProductPopularSerializer(serializers.ModelSerializer):
#     tags = serializers.SerializerMethodField()
#     images = serializers.SerializerMethodField()
#     reviews = serializers.SerializerMethodField()
#     rating = serializers.SerializerMethodField()
#
#     class Meta:
#         model = Product
#         fields = ['id', 'category', 'price', 'count', 'date', 'title', 'description',
#                   'freeDelivery', 'images', 'tags', 'reviews', 'rating']
#
#     def get_tags(self, obj):
#         return TagSerializer(obj.tags.all(), many=True).data
#
#     def get_images(self, obj):
#         return ImageSerializer(obj.images.all(), many=True).data
#
#     def get_reviews(self, obj):
#         return 0
#
#     def get_rating(self, obj):
#         return 0.0