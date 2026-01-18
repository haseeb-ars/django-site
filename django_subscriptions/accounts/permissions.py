from rest_framework.permissions import BasePermission

from subscriptions.models import Subscription


class IsActiveSubscriber(BasePermission):
    message = 'Active subscription required.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return Subscription.objects.filter(user=request.user, status=Subscription.STATUS_ACTIVE).exists()
