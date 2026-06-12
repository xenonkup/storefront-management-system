from rest_framework import serializers

from products.models import Product
from products.serializers import ProductSerializer

from .models import Cart, CartItem, Order, OrderItem


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        source='product', queryset=Product.objects.all(), write_only=True
    )

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity']

    def validate(self, attrs):
        product = attrs.get('product') or (self.instance and self.instance.product)
        quantity = attrs.get('quantity', self.instance.quantity if self.instance else 1)
        if quantity > product.quantity:
            raise serializers.ValidationError(
                {'quantity': f'Only {product.quantity} unit(s) available.'}
            )
        return attrs


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total']

    def get_total(self, cart) -> str:
        return str(
            sum(item.product.unit_price * item.quantity for item in cart.items.all())
        )


class OrderItemSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='product.title', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'title', 'quantity', 'unit_price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'status', 'created_at', 'items', 'total']

    def get_total(self, order) -> str:
        return str(order.total)
