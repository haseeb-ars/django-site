from django.conf import settings
from django.db import models

from catalog.models import Product


class UsageEvent(models.Model):
    EVENT_CHOICES = [
        ('view', 'View'),
        ('login', 'Login'),
        ('checkout_start', 'Checkout started'),
        ('jwt_issue', 'JWT issue'),
        ('jwt_refresh', 'JWT refresh'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL)
    event_type = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=['event_type', 'created_at'])]

