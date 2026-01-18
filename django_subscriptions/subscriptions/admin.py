from django.contrib import admin

from .models import Subscription


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'status', 'start_date', 'end_date', 'updated_at')
    list_filter = ('status', 'product')
    search_fields = ('user__username', 'product__name')
