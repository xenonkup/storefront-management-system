from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CartItemViewSet, CartView, CheckoutView, OrderListView

router = DefaultRouter()
router.register('cart/items', CartItemViewSet, basename='cart-item')

urlpatterns = [
    path('cart/', CartView.as_view(), name='cart'),
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('orders/', OrderListView.as_view(), name='order-list'),
] + router.urls
