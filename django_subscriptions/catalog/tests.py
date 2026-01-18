from django.test import TestCase
from django.urls import reverse

from .models import Product


class CatalogTests(TestCase):
    def test_inactive_products_hidden(self):
        Product.objects.create(name='A', slug='a', price='10.00', active=False)
        resp = self.client.get(reverse('catalog:product_list'))
        self.assertContains(resp, 'No active products', status_code=200)

    def test_product_detail_works(self):
        p = Product.objects.create(name='B', slug='b', price='12.50', active=True)
        resp = self.client.get(reverse('catalog:product_detail', kwargs={'slug': 'b'}))
        self.assertContains(resp, 'B')
