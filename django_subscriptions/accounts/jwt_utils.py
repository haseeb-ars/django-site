from __future__ import annotations

import time
from dataclasses import dataclass

import jwt
from django.conf import settings


@dataclass(frozen=True)
class TokenPair:
    access: str
    refresh: str
    access_exp: int
    refresh_exp: int


def _now() -> int:
    return int(time.time())


def issue_tokens(*, user_id: int, username: str) -> TokenPair:
    now = _now()
    access_exp = now + settings.JWT_ACCESS_TTL_SECONDS
    refresh_exp = now + settings.JWT_REFRESH_TTL_SECONDS

    access_payload = {
        'sub': str(user_id),
        'username': username,
        'iat': now,
        'exp': access_exp,
        'iss': settings.JWT_ISSUER,
        'type': 'access',
    }
    refresh_payload = {
        'sub': str(user_id),
        'iat': now,
        'exp': refresh_exp,
        'iss': settings.JWT_ISSUER,
        'type': 'refresh',
    }

    access = jwt.encode(access_payload, settings.SECRET_KEY, algorithm='HS256')
    refresh = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm='HS256')

    return TokenPair(access=access, refresh=refresh, access_exp=access_exp, refresh_exp=refresh_exp)


def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'], issuer=settings.JWT_ISSUER)
