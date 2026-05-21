import json
import django_filters
from .models import Product

import json


def filter_catalog_queryset(queryset, params):
    """Применяет фильтры каталога к queryset."""

    name = params.get('filter[name]')
    if name:
        queryset = queryset.filter(title__icontains=name)

    min_price = params.get('filter[minPrice]')
    if min_price:
        queryset = queryset.filter(price__gte=min_price)

    max_price = params.get('filter[maxPrice]')
    if max_price:
        queryset = queryset.filter(price__lte=max_price)

    if params.get('filter[freeDelivery]') == 'true':
        queryset = queryset.filter(freeDelivery=True)

    if params.get('filter[available]') == 'true':
        queryset = queryset.filter(count__gt=0)

    category = params.get('category')
    if category:
        queryset = queryset.filter(category_id=category)

    tags = params.getlist('tags')
    if tags:
        try:
            tag_ids = [int(t) for t in tags]
            queryset = queryset.filter(tags__id__in=tag_ids).distinct()
        except (ValueError, TypeError):
            pass

    return queryset
