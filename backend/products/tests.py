import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Product

# 1x1 transparent GIF — smallest valid image for upload tests.
TINY_GIF = (
    b'GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00!\xf9\x04'
    b'\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D'
    b'\x01\x00;'
)


def make_image(name='test.gif'):
    return SimpleUploadedFile(name, TINY_GIF, content_type='image/gif')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProductAPITests(APITestCase):
    def setUp(self):
        self.seller = User.objects.create_user(
            username='seller1', password='pass', role='seller'
        )
        self.other_seller = User.objects.create_user(
            username='seller2', password='pass', role='seller'
        )
        self.buyer = User.objects.create_user(
            username='buyer1', password='pass', role='buyer'
        )
        self.product = Product.objects.create(
            seller=self.seller,
            title='Widget',
            description='A widget',
            image=make_image(),
            unit_price='9.99',
            quantity=5,
        )

    def list_url(self):
        return reverse('product-list')

    def detail_url(self, pk=None):
        return reverse('product-detail', args=[pk or self.product.pk])

    def test_browsing_requires_auth(self):
        response = self.client.get(self.list_url())
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_buyer_can_browse_and_view_detail(self):
        self.client.force_authenticate(self.buyer)
        response = self.client.get(self.list_url())
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

        detail = self.client.get(self.detail_url())
        self.assertEqual(detail.status_code, status.HTTP_200_OK)
        self.assertEqual(detail.data['title'], 'Widget')
        self.assertTrue(detail.data['in_stock'])

    def test_seller_can_create_product(self):
        self.client.force_authenticate(self.seller)
        response = self.client.post(self.list_url(), {
            'title': 'Gadget',
            'description': 'Shiny',
            'image': make_image('gadget.gif'),
            'unit_price': '19.50',
            'quantity': 3,
        }, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            Product.objects.get(title='Gadget').seller, self.seller
        )

    def test_buyer_cannot_create_product(self):
        self.client.force_authenticate(self.buyer)
        response = self.client.post(self.list_url(), {
            'title': 'Nope',
            'image': make_image(),
            'unit_price': '1.00',
            'quantity': 1,
        }, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_edit_product(self):
        self.client.force_authenticate(self.seller)
        response = self.client.patch(self.detail_url(), {'quantity': 10})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_non_owner_seller_cannot_edit_product(self):
        self.client.force_authenticate(self.other_seller)
        response = self.client.patch(self.detail_url(), {'quantity': 0})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_delete_product(self):
        self.client.force_authenticate(self.seller)
        response = self.client.delete(self.detail_url())
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_negative_price_rejected(self):
        self.client.force_authenticate(self.seller)
        response = self.client.post(self.list_url(), {
            'title': 'Bad',
            'image': make_image(),
            'unit_price': '-5.00',
            'quantity': 1,
        }, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_by_price_and_stock(self):
        Product.objects.create(
            seller=self.seller, title='Pricey', image=make_image(),
            unit_price='100.00', quantity=0,
        )
        self.client.force_authenticate(self.buyer)

        cheap = self.client.get(self.list_url(), {'max_price': '50'})
        self.assertEqual(cheap.data['count'], 1)
        self.assertEqual(cheap.data['results'][0]['title'], 'Widget')

        in_stock = self.client.get(self.list_url(), {'in_stock': 'true'})
        self.assertEqual(in_stock.data['count'], 1)
        self.assertEqual(in_stock.data['results'][0]['title'], 'Widget')

    def test_search_by_title(self):
        self.client.force_authenticate(self.buyer)
        response = self.client.get(self.list_url(), {'search': 'widg'})
        self.assertEqual(response.data['count'], 1)
