import tempfile

from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from products.models import Product
from products.tests import make_image

from .models import Order


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class CartTests(APITestCase):
    def setUp(self):
        self.seller = User.objects.create_user(
            username='seller1', password='pass', role='seller'
        )
        self.buyer = User.objects.create_user(
            username='buyer1', password='pass', role='buyer'
        )
        self.product = Product.objects.create(
            seller=self.seller, title='Widget', image=make_image(),
            unit_price='10.00', quantity=5,
        )
        self.client.force_authenticate(self.buyer)

    def add_item(self, quantity=1, product=None):
        return self.client.post(reverse('cart-item-list'), {
            'product_id': (product or self.product).pk,
            'quantity': quantity,
        })

    def test_cart_is_buyer_only(self):
        self.client.force_authenticate(self.seller)
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_add_item_to_cart(self):
        response = self.add_item(quantity=2)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        cart = self.client.get(reverse('cart'))
        self.assertEqual(len(cart.data['items']), 1)
        self.assertEqual(cart.data['total'], '20.00')

    def test_adding_same_product_merges_quantity(self):
        self.add_item(quantity=2)
        self.add_item(quantity=1)
        cart = self.client.get(reverse('cart'))
        self.assertEqual(len(cart.data['items']), 1)
        self.assertEqual(cart.data['items'][0]['quantity'], 3)

    def test_cannot_add_more_than_stock(self):
        response = self.add_item(quantity=6)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_merge_cannot_exceed_stock(self):
        self.add_item(quantity=3)
        response = self.add_item(quantity=3)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class CheckoutTests(APITestCase):
    def setUp(self):
        self.seller = User.objects.create_user(
            username='seller1', password='pass', role='seller'
        )
        self.buyer = User.objects.create_user(
            username='buyer1', password='pass', role='buyer'
        )
        self.product = Product.objects.create(
            seller=self.seller, title='Widget', image=make_image(),
            unit_price='10.00', quantity=5,
        )
        self.client.force_authenticate(self.buyer)

    def fill_cart(self, quantity):
        self.client.post(reverse('cart-item-list'), {
            'product_id': self.product.pk,
            'quantity': quantity,
        })

    def test_checkout_creates_order_and_decrements_stock(self):
        self.fill_cart(quantity=3)
        response = self.client.post(reverse('checkout'))
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 2)

        order = Order.objects.get(buyer=self.buyer)
        item = order.items.get()
        self.assertEqual(item.quantity, 3)
        self.assertEqual(str(item.unit_price), '10.00')
        self.assertEqual(response.data['total'], '30.00')

    def test_checkout_clears_cart(self):
        self.fill_cart(quantity=1)
        self.client.post(reverse('checkout'))
        cart = self.client.get(reverse('cart'))
        self.assertEqual(cart.data['items'], [])

    def test_checkout_empty_cart_rejected(self):
        response = self.client.post(reverse('checkout'))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_checkout_rejects_oversell(self):
        # Stock drops after the item was added to the cart.
        self.fill_cart(quantity=5)
        self.product.quantity = 2
        self.product.save()

        response = self.client.post(reverse('checkout'))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Nothing was committed: no order, stock unchanged.
        self.assertFalse(Order.objects.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 2)

    def test_order_price_snapshot_survives_price_change(self):
        self.fill_cart(quantity=1)
        self.client.post(reverse('checkout'))

        self.product.unit_price = '99.00'
        self.product.save()

        orders = self.client.get(reverse('order-list'))
        self.assertEqual(orders.data['results'][0]['total'], '10.00')

    def test_seller_cannot_checkout(self):
        self.client.force_authenticate(self.seller)
        response = self.client.post(reverse('checkout'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
