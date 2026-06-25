from django.contrib import admin

from .models import Category, Image, Product, Review, Sale, Tag


class ProductImageInline(admin.TabularInline):
    model = Product.images.through
    extra = 1
    verbose_name = 'Изображение'
    verbose_name_plural = 'Изображения'


class ProductTagInline(admin.TabularInline):
    model = Product.tags.through
    extra = 1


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
    inlines = [ProductImageInline, ProductTagInline]
    exclude = ('images', 'tags')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['author', 'product', 'rate', 'date']
    list_filter = ['rate', 'date']


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ['alt', 'src']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['product', 'salePrice', 'dateFrom', 'dateTo']
    list_filter = ['dateFrom', 'dateTo']
    search_fields = ['product__title']
