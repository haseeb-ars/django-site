from __future__ import annotations

from datetime import datetime, timezone

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django_otp.decorators import otp_required
from django_ratelimit.decorators import ratelimit
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response

from dashboard.services import track_event
from subscriptions.models import Subscription

from .forms import SignupForm
from .jwt_service import create_token_pair, decode_token
from .permissions import IsActiveSubscriber
from .auth import CookieJWTAuthentication


def _set_cookie(response, name: str, value: str, max_age: int):
    response.set_cookie(
        name,
        value,
        max_age=max_age,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite=settings.JWT_COOKIE_SAMESITE,
    )


def _del_cookie(response, name: str):
    response.delete_cookie(name, samesite=settings.JWT_COOKIE_SAMESITE)


def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            track_event(request, event_type='login', product=None)
            return redirect('catalog:product_list')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
@otp_required
@ratelimit(key='user', rate='10/m', block=True)
@require_POST
def jwt_issue(request):
    # Only active subscribers may get JWTs
    if not Subscription.objects.filter(user=request.user, status=Subscription.STATUS_ACTIVE).exists():
        return JsonResponse({'detail': 'Active subscription required.'}, status=403)

    pair = create_token_pair(request.user.id)
    resp = JsonResponse({'access_expires_at': pair.access_exp, 'refresh_expires_at': pair.refresh_exp})
    _set_cookie(resp, settings.JWT_COOKIE_NAME, pair.access, settings.JWT_ACCESS_TTL_SECONDS)
    _set_cookie(resp, settings.JWT_REFRESH_COOKIE_NAME, pair.refresh, settings.JWT_REFRESH_TTL_SECONDS)
    track_event(request, event_type='jwt_issue', product=None)
    return resp


@login_required
@otp_required
@ratelimit(key='user', rate='10/m', block=True)
@require_POST
def jwt_refresh(request):
    refresh_token = request.COOKIES.get(settings.JWT_REFRESH_COOKIE_NAME)
    if not refresh_token:
        return JsonResponse({'detail': 'Missing refresh token.'}, status=401)
    try:
        payload = decode_token(refresh_token)
    except Exception:
        return JsonResponse({'detail': 'Invalid refresh token.'}, status=401)
    if payload.get('type') != 'refresh':
        return JsonResponse({'detail': 'Wrong token type.'}, status=401)

    # Subscriber-only refresh as well
    if not Subscription.objects.filter(user=request.user, status=Subscription.STATUS_ACTIVE).exists():
        return JsonResponse({'detail': 'Active subscription required.'}, status=403)

    pair = create_token_pair(request.user.id)
    resp = JsonResponse({'access_expires_at': pair.access_exp, 'refresh_expires_at': pair.refresh_exp})
    _set_cookie(resp, settings.JWT_COOKIE_NAME, pair.access, settings.JWT_ACCESS_TTL_SECONDS)
    _set_cookie(resp, settings.JWT_REFRESH_COOKIE_NAME, pair.refresh, settings.JWT_REFRESH_TTL_SECONDS)
    track_event(request, event_type='jwt_refresh', product=None)
    return resp


@login_required
@require_POST
def jwt_logout(request):
    resp = JsonResponse({'detail': 'Logged out'})
    _del_cookie(resp, settings.JWT_COOKIE_NAME)
    _del_cookie(resp, settings.JWT_REFRESH_COOKIE_NAME)
    return resp


@api_view(['GET'])
@authentication_classes([CookieJWTAuthentication])
@permission_classes([IsActiveSubscriber])
def whoami_api(request):
    return Response({'id': request.user.id, 'username': request.user.username})
