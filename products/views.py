from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView

from products.models import Category, Product
from products.serializers import CategorySerializer, ProductDetailSerializer, ProductPopularSerializer


class CategoryListView(ListAPIView):
    queryset = Category.objects.filter(parent=None).prefetch_related('subcategories')
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class ProductDetailView(RetrieveAPIView):
    queryset = (
        Product.objects
        .select_related('category')
        .prefetch_related('images', 'tags')
    )
    serializer_class = ProductDetailSerializer
    permission_classes = [AllowAny]


class ProductPopularView(ListAPIView):
    queryset = (
        Product.objects
        .select_related('category')
        .prefetch_related('images', 'tags')
        .order_by('sort_index', '-purchase_count')[:8]
    )
    serializer_class = ProductPopularSerializer
    permission_classes = [AllowAny]


class ProductLimitedView(ListAPIView):
    queryset = (
        Product.objects
        .filter(is_limited=True)
        .select_related('category')
        .prefetch_related('images', 'tags')
        .order_by('sort_index')[:16]
    )
    serializer_class = ProductPopularSerializer
    permission_classes = [AllowAny]


class ProductBannerView(ListAPIView):
    queryset = (
        Product.objects
        .filter(is_banner=True)
        .select_related('category')
        .prefetch_related('images', 'tags')
        .order_by('sort_index')[:16]
    )
    serializer_class = ProductPopularSerializer
    permission_classes = [AllowAny]


