from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase

from catalog.models import Product
from .models import Subscription

User = get_user_model()


class SubscriptionTests(TestCase):
    def test_unique_active_subscription_per_product(self):
        u = User.objects.create_user(username='u', password='p')
        p = Product.objects.create(name='P', slug='p', price='9.99', active=True)
        Subscription.objects.create(user=u, product=p, status=Subscription.STATUS_ACTIVE)
        with self.assertRaises(IntegrityError):
            Subscription.objects.create(user=u, product=p, status=Subscription.STATUS_ACTIVE)
