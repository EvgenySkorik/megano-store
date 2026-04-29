from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Category
from products.serializers import CategorySerializer


class CategoryListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        categories = Category.objects.filter(parent=None).all()
        # categories = Category.objects.rela
        serializer = CategorySerializer(categories, many=True)
        print(serializer.data)
        return Response(serializer.data)
