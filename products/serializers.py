from rest_framework import serializers

from products.models import Category, Product, Tag, Review, Sale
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


class ProductDetailSerializer(serializers.ModelSerializer):
    tags = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields =  ['id', 'category', 'price', 'count', 'date', 'title',
          'description', 'fullDescription', 'freeDelivery',
          'images', 'tags', 'reviews', 'rating']

    def get_images(self, obj):
        images = obj.images.all()
        if images.exists():
            return ImageSerializer(images, many=True).data
        return [{'src': '', 'alt': ''}]

    def get_tags(self, obj):
        tags_list = obj.tags.all().values_list('name', flat=True)
        return tags_list

    def get_reviews(self, obj):
        reviews = obj.reviews.all()
        if reviews.exists():
            return ReviewSerializer(reviews, many=True).data
        return []

    def get_rating(self, obj):
        reviews = obj.reviews.all()
        if reviews.exists():
            return round(sum(r.rate for r in reviews) / reviews.count(), 1)
        return 0.0


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']

class ProductShortSerializer(serializers.ModelSerializer):
    tags = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'category', 'price', 'count', 'date', 'title', 'description',
                  'freeDelivery', 'images', 'tags', 'reviews', 'rating']

    def get_tags(self, obj):
        return TagSerializer(obj.tags.all(), many=True).data

    def get_images(self, obj):
        images = obj.images.all()
        if images.exists():
            return ImageSerializer(images, many=True).data
        return [{'src': '', 'alt': ''}]

    def get_reviews(self, obj):
        return obj.reviews.count()

    def get_rating(self, obj):
        reviews = obj.reviews.all()
        if reviews.exists():
            return round(sum(r.rate for r in reviews) / reviews.count(), 1)
        return 0.0

class ReviewSerializer(serializers.ModelSerializer):
    date = serializers.DateTimeField(format='%Y-%m-%d %H:%M', read_only=True)

    class Meta:
        model = Review
        fields = ['author', 'email', 'text', 'rate', 'date']


class SaleSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='product.id')
    title = serializers.CharField(source='product.title')
    images = serializers.SerializerMethodField()
    price = serializers.DecimalField(source='product.price', max_digits=20, decimal_places=2)

    class Meta:
        model = Sale
        fields = ['id', 'price', 'salePrice', 'dateFrom', 'dateTo', 'title', 'images']

    def get_images(self, obj):
        return ImageSerializer(obj.product.images.all(), many=True).data