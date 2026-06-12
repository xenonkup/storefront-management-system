from django_filters import rest_framework as filters
from rest_framework import viewsets

from .models import Product
from .permissions import IsListingOwnerOrReadOnly, IsSellerOrReadOnly
from .serializers import ProductSerializer


class ProductFilter(filters.FilterSet):
    min_price = filters.NumberFilter(field_name='unit_price', lookup_expr='gte')
    max_price = filters.NumberFilter(field_name='unit_price', lookup_expr='lte')
    in_stock = filters.BooleanFilter(method='filter_in_stock')
    seller = filters.NumberFilter(field_name='seller_id')
    mine = filters.BooleanFilter(method='filter_mine')

    class Meta:
        model = Product
        fields = ['min_price', 'max_price', 'in_stock', 'seller', 'mine']

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(quantity__gt=0) if value else queryset.filter(quantity=0)

    def filter_mine(self, queryset, name, value):
        if value and self.request.user.is_authenticated:
            return queryset.filter(seller=self.request.user)
        return queryset


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('seller')
    serializer_class = ProductSerializer
    permission_classes = [IsSellerOrReadOnly, IsListingOwnerOrReadOnly]
    filterset_class = ProductFilter
    search_fields = ['title', 'description']
    ordering_fields = ['unit_price', 'created_at']

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)
