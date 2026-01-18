from django.contrib.auth import get_user_model
from django.test import TestCase, RequestFactory

from catalog.models import Product
from subscriptions.models import Subscription
from .jwt_service import create_token_pair, decode_token
from .permissions import IsActiveSubscriber

User = get_user_model()


class JWTTests(TestCase):
    def test_jwt_round_trip(self):
        u = User.objects.create_user(username='u', password='p')
        pair = create_token_pair(u.id)
        payload = decode_token(pair.access)
        self.assertEqual(payload['sub'], str(u.id))
        self.assertEqual(payload['type'], 'access')


class PermissionTests(TestCase):
    def test_is_active_subscriber_permission(self):
        rf = RequestFactory()
        req = rf.get('/')
        u = User.objects.create_user(username='u', password='p')
        req.user = u
        perm = IsActiveSubscriber()
        self.assertFalse(perm.has_permission(req, None))
        p = Product.objects.create(name='P', slug='p', price='1.00', active=True)
        Subscription.objects.create(user=u, product=p, status=Subscription.STATUS_ACTIVE)
        self.assertTrue(perm.has_permission(req, None))
