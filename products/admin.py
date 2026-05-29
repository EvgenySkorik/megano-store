from django.contrib import admin
from .models import Category, Tag, Product, Review, Image


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'parent']
    search_fields = ['title']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'category']
    list_filter = ['category']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'count', 'category', 'is_limited', 'is_banner']
    list_filter = ['category', 'is_limited', 'is_banner', 'freeDelivery']
    search_fields = ['title', 'description']
    filter_horizontal = ['tags', 'images']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['author', 'product', 'rate', 'date']
    list_filter = ['rate', 'date']


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ['alt', 'src']
