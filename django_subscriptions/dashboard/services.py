from __future__ import annotations

from collections import defaultdict
from datetime import date

from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth

from payments.models import PaymentRecord
from subscriptions.models import Subscription

from .models import UsageEvent


def track_event(request, event_type: str, product=None) -> None:
    user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
    UsageEvent.objects.create(user=user, product=product, event_type=event_type)


def get_dashboard_metrics() -> dict:
    total_subscribers = Subscription.objects.values('user').distinct().count()
    active_subscriptions = Subscription.objects.filter(status=Subscription.STATUS_ACTIVE).count()

    # Revenue per month from paid PaymentRecord rows (sum of product price)
    revenue_qs = (
        PaymentRecord.objects.filter(payment_status='paid')
        .select_related('product')
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(revenue=Sum('product__price'))
        .order_by('month')
    )
    revenue_per_month = [
        {'month': r['month'].strftime('%Y-%m') if r['month'] else 'unknown', 'revenue': float(r['revenue'] or 0)}
        for r in revenue_qs
    ]

    # Conversion rate: checkout_start -> active subscription (rough)
    checkout_starts = UsageEvent.objects.filter(event_type='checkout_start').count()
    conversions = Subscription.objects.filter(status=Subscription.STATUS_ACTIVE).count()
    conversion_rate = (conversions / checkout_starts * 100.0) if checkout_starts else 0.0

    top_products = (
        Subscription.objects.filter(status=Subscription.STATUS_ACTIVE)
        .values('product__name')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )
    top_products_list = [{'name': tp['product__name'], 'count': tp['count']} for tp in top_products]

    active_users = UsageEvent.objects.values('user').distinct().count()

    usage_by_type = (
        UsageEvent.objects.values('event_type')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    usage_activity = [{'event_type': u['event_type'], 'count': u['count']} for u in usage_by_type]

    return {
        'total_subscribers': total_subscribers,
        'active_subscriptions': active_subscriptions,
        'revenue_per_month': revenue_per_month,
        'conversion_rate': round(conversion_rate, 2),
        'top_products': top_products_list,
        'active_users': active_users,
        'usage_activity': usage_activity,
    }
