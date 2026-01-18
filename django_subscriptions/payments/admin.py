from django.contrib import admin

from .models import PaymentRecord, ProcessedWebhookEvent


@admin.register(PaymentRecord)
class PaymentRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'provider', 'payment_status', 'checkout_session_id', 'updated_at')
    search_fields = ('user__username', 'checkout_session_id', 'invoice_id')
    list_filter = ('payment_status', 'provider')


@admin.register(ProcessedWebhookEvent)
class ProcessedWebhookEventAdmin(admin.ModelAdmin):
    list_display = ('provider', 'event_id', 'created_at')
    search_fields = ('event_id',)
