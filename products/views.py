from datetime import date

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework.filters import OrderingFilter
from rest_framework.generics import ListAPIView, RetrieveAPIView, get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from products.filters import filter_catalog_queryset
from products.models import Category, Product, Sale, Tag
from products.paginations import CatalogPagination
from products.serializers import (
    CategorySerializer,
    ProductDetailSerializer,
    ProductShortSerializer,
    ReviewSerializer,
    SaleSerializer,
    TagSerializer,
)


class CategoryListView(ListAPIView):
    queryset = Category.objects.filter(parent=None).prefetch_related('subcategories')
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

    @extend_schema(tags=['catalog'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProductDetailView(RetrieveAPIView):
    queryset = (
        Product.objects
        .select_related('category')
        .prefetch_related('images', 'tags', 'reviews')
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
    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]

    @extend_schema(tags=['catalog'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProductLimitedView(ListAPIView):
    queryset = (
        Product.objects
        .filter(is_limited=True)
        .select_related('category')
        .prefetch_related('images', 'tags')
        .order_by('sort_index')[:16]
    )
    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]

    @extend_schema(tags=['catalog'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProductBannerView(ListAPIView):
    queryset = (
        Product.objects
        .filter(is_banner=True)
        .select_related('category')
        .prefetch_related('images', 'tags')
        .order_by('sort_index')[:16]
    )
    serializer_class = ProductShortSerializer
    permission_classes = [AllowAny]

    @extend_schema(tags=['catalog'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ReviewCreateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if request.user.is_authenticated:
            data = request.data.copy()
            if not data.get('author'):
                data['author'] = request.user.fullName or request.user.email
            if not data.get('email'):
                data['email'] = request.user.email
        else:
            data = request.data

        serializer = ReviewSerializer(data=data)
        if serializer.is_valid():
            serializer.save(product=product)
            reviews = product.reviews.all()
            return Response(ReviewSerializer(reviews, many=True).data, status=200)
        return Response(serializer.errors, status=500)


class CatalogView(ListAPIView):
    queryset = (
        Product.objects
        .select_related('category')
        .prefetch_related('images', 'tags')
        .all()
    )
    serializer_class = ProductShortSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ['rating', 'price', 'reviews', 'date']
    ordering = ['-date']
    pagination_class = CatalogPagination
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        return filter_catalog_queryset(queryset, self.request.query_params)


class TagsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        category_id = request.query_params.get('category')
        if category_id:
            tags = Tag.objects.filter(category_id=category_id)
        else:
            tags = Tag.objects.all()

        serializer = TagSerializer(tags, many=True)
        return Response(serializer.data)


class SaleListView(ListAPIView):
    serializer_class = SaleSerializer
    pagination_class = CatalogPagination
    permission_classes = [AllowAny]

    def get_queryset(self):
        today = date.today()
        return Sale.objects.filter(
            dateFrom__lte=today,
            dateTo__gte=today
        ).select_related('product').prefetch_related('product__images')

    @extend_schema(tags=['catalog'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
