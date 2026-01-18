from __future__ import annotations

from typing import Optional, Tuple

from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import authentication
from rest_framework.exceptions import AuthenticationFailed

from .jwt_service import decode_token

User = get_user_model()


class CookieJWTAuthentication(authentication.BaseAuthentication):
    """DRF authentication reading JWT access token from an HTTP-only cookie."""

    def authenticate(self, request) -> Optional[Tuple[User, None]]:
        token = request.COOKIES.get(settings.JWT_COOKIE_NAME)
        if not token:
            return None
        try:
            payload = decode_token(token)
        except Exception as exc:
            raise AuthenticationFailed('Invalid token') from exc
        if payload.get('type') != 'access':
            raise AuthenticationFailed('Wrong token type')
        user_id = payload.get('sub')
        try:
            user = User.objects.get(pk=user_id, is_active=True)
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found')
        return (user, None)
