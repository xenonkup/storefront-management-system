from django.db import transaction
from rest_framework import generics, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .models import Cart, CartItem, Order, OrderItem
from .permissions import IsBuyer
from .serializers import CartItemSerializer, CartSerializer, OrderSerializer


def get_or_create_cart(user) -> Cart:
    cart, _ = Cart.objects.get_or_create(buyer=user)
    return cart


class CartView(generics.RetrieveAPIView):
    """GET /api/cart/ — current buyer's cart."""

    serializer_class = CartSerializer
    permission_classes = [IsBuyer]

    def get_object(self):
        return get_or_create_cart(self.request.user)


class CartItemViewSet(viewsets.ModelViewSet):
    """POST/PATCH/DELETE /api/cart/items/ — manage items in the cart."""

    serializer_class = CartItemSerializer
    permission_classes = [IsBuyer]
    http_method_names = ['post', 'patch', 'delete']

    def get_queryset(self):
        return CartItem.objects.filter(cart__buyer=self.request.user)

    def create(self, request, *args, **kwargs):
        cart = get_or_create_cart(request.user)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data['product']
        quantity = serializer.validated_data['quantity']

        existing = cart.items.filter(product=product).first()
        if existing:
            new_quantity = existing.quantity + quantity
            if new_quantity > product.quantity:
                return Response(
                    {'quantity': f'Only {product.quantity} unit(s) available.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            existing.quantity = new_quantity
            existing.save()
            serializer = self.get_serializer(existing)
        else:
            serializer.save(cart=cart)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CheckoutView(APIView):
    """POST /api/checkout/ — turn the cart into an order and decrement stock."""

    permission_classes = [IsBuyer]

    def post(self, request):
        cart = get_or_create_cart(request.user)
        items = list(cart.items.select_related('product'))
        if not items:
            return Response(
                {'detail': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            # Lock product rows so concurrent checkouts cannot oversell.
            products = {
                p.pk: p
                for p in Product.objects.select_for_update().filter(
                    pk__in=[item.product_id for item in items]
                )
            }

            errors = {}
            for item in items:
                product = products[item.product_id]
                if item.quantity > product.quantity:
                    errors[product.title] = (
                        f'Only {product.quantity} unit(s) available, '
                        f'requested {item.quantity}.'
                    )
            if errors:
                return Response(errors, status=status.HTTP_400_BAD_REQUEST)

            order = Order.objects.create(buyer=request.user)
            for item in items:
                product = products[item.product_id]
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item.quantity,
                    unit_price=product.unit_price,
                )
                product.quantity -= item.quantity
                product.save(update_fields=['quantity'])
            cart.items.all().delete()

        return Response(
            OrderSerializer(order).data, status=status.HTTP_201_CREATED
        )


class OrderListView(generics.ListAPIView):
    """GET /api/orders/ — buyer's order history."""

    serializer_class = OrderSerializer
    permission_classes = [IsBuyer]

    def get_queryset(self):
        return (
            Order.objects.filter(buyer=self.request.user)
            .prefetch_related('items__product')
        )
