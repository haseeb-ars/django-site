from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Subscription


@login_required
def my_subscriptions(request):
    subs = Subscription.objects.select_related('product').filter(user=request.user)
    return render(request, 'subscriptions/my_subscriptions.html', {'subscriptions': subs})
