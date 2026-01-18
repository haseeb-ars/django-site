from __future__ import annotations

from datetime import date

import stripe
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt

from catalog.models import Product
from dashboard.services import track_event
from subscriptions.models import Subscription

from .models import PaymentRecord, ProcessedWebhookEvent


@login_required
@transaction.atomic
def start_checkout(request, product_id: int):
    product = get_object_or_404(Product, id=product_id, active=True)

    # Prevent duplicate active subscription
    if Subscription.objects.filter(user=request.user, product=product, status=Subscription.STATUS_ACTIVE).exists():
        return redirect('subscriptions:my_subscriptions')

    # Create pending subscription (or reuse newest pending)
    sub = Subscription.objects.create(user=request.user, product=product, status=Subscription.STATUS_PENDING)

    if not settings.STRIPE_SECRET_KEY:
        return JsonResponse({'detail': 'Stripe is not configured. Set STRIPE_SECRET_KEY.'}, status=500)

    stripe.api_key = settings.STRIPE_SECRET_KEY

    session = stripe.checkout.Session.create(
        mode='payment',
        success_url=settings.STRIPE_SUCCESS_URL,
        cancel_url=settings.STRIPE_CANCEL_URL,
        line_items=[
            {
                'price_data': {
                    'currency': 'gbp',
                    'product_data': {'name': product.name},
                    'unit_amount': int(product.price * 100),
                },
                'quantity': 1,
            }
        ],
        metadata={
            'subscription_id': str(sub.id),
            'product_id': str(product.id),
            'user_id': str(request.user.id),
        },
    )

    PaymentRecord.objects.create(
        user=request.user,
        product=product,
        subscription=sub,
        provider='stripe',
        checkout_session_id=session.id,
        payment_status='pending',
    )

    track_event(request, event_type='checkout_start', product=product)
    return redirect(session.url)


@csrf_exempt
def stripe_webhook(request):
    if not settings.STRIPE_WEBHOOK_SECRET:
        return HttpResponse('Webhook not configured', status=500)

    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')

    try:
        event = stripe.Webhook.construct_event(payload=payload, sig_header=sig_header, secret=settings.STRIPE_WEBHOOK_SECRET)
    except Exception:
        return HttpResponse('Invalid signature', status=400)

    event_id = event.get('id')
    if not event_id:
        return HttpResponse('Missing event id', status=400)

    # Idempotency
    if ProcessedWebhookEvent.objects.filter(event_id=event_id).exists():
        return HttpResponse('Already processed', status=200)

    with transaction.atomic():
        ProcessedWebhookEvent.objects.create(event_id=event_id, provider='stripe')

        if event.get('type') == 'checkout.session.completed':
            session = event['data']['object']
            session_id = session.get('id')
            metadata = session.get('metadata', {}) or {}

            pr = PaymentRecord.objects.select_for_update().filter(checkout_session_id=session_id).first()
            if pr:
                pr.payment_status = 'paid'
                pr.invoice_id = session.get('invoice') or ''
                pr.save(update_fields=['payment_status', 'invoice_id', 'updated_at'])

                sub_id = metadata.get('subscription_id')
                if sub_id:
                    sub = Subscription.objects.select_for_update().filter(id=sub_id).first()
                    if sub and sub.status != Subscription.STATUS_ACTIVE:
                        sub.status = Subscription.STATUS_ACTIVE
                        sub.start_date = date.today()
                        sub.end_date = None
                        sub.save(update_fields=['status', 'start_date', 'end_date', 'updated_at'])

    return HttpResponse('ok', status=200)
