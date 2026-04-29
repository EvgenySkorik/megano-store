from rest_framework import serializers

from products.models import Category
from users.serializers import ImageSerializer


class CategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'title', 'image', 'subcategories']

    def get_image(self, obj):
        if obj.image:
            return ImageSerializer(obj.image).data
        return {'src': '', 'alt': ''}

    def get_subcategories(self, obj):
        return CategorySerializer(obj.subcategories.all(), many=True).data




