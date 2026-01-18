from django.conf import settings
from django.db import models

from catalog.models import Product
from subscriptions.models import Subscription


class PaymentRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    subscription = models.ForeignKey(Subscription, on_delete=models.SET_NULL, null=True, blank=True)
    provider = models.CharField(max_length=50, default='stripe')
    checkout_session_id = models.CharField(max_length=255, unique=True)
    invoice_id = models.CharField(max_length=255, blank=True)
    payment_status = models.CharField(max_length=50, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ProcessedWebhookEvent(models.Model):
    provider = models.CharField(max_length=50, default='stripe')
    event_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
