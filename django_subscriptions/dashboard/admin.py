from django.contrib import admin

from .models import UsageEvent


@admin.register(UsageEvent)
class UsageEventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'user', 'product', 'created_at')
    list_filter = ('event_type',)
    search_fields = ('user__username', 'product__name')
