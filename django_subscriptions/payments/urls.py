from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('payments/checkout/<int:product_id>/', views.start_checkout, name='start_checkout'),
    path('payments/webhook/stripe/', views.stripe_webhook, name='stripe_webhook'),
]
