import json

from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render
from django_otp.decorators import otp_required

from .services import get_dashboard_metrics


def staff_required(view_func):
    return user_passes_test(lambda u: u.is_active and u.is_staff)(view_func)


@staff_required
@otp_required
def dashboard_view(request):
    metrics = get_dashboard_metrics()
    context = {
        'metrics': metrics,
        'revenue_labels': json.dumps([r['month'] for r in metrics['revenue_per_month']]),
        'revenue_values': json.dumps([r['revenue'] for r in metrics['revenue_per_month']]),
        'top_labels': json.dumps([p['name'] for p in metrics['top_products']]),
        'top_values': json.dumps([p['count'] for p in metrics['top_products']]),
        'usage_labels': json.dumps([u['event_type'] for u in metrics['usage_activity']]),
        'usage_values': json.dumps([u['count'] for u in metrics['usage_activity']]),
    }
    return render(request, 'dashboard/dashboard.html', context)
