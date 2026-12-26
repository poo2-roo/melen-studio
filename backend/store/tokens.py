import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings
from django.contrib.auth import get_user_model

from .models import LoginChallenge, RefreshToken

User = get_user_model()


def _signing_key():
    raw = settings.JWT_SIGNING_KEY
    if isinstance(raw, str):
        raw = raw.encode()
    if len(raw) >= 32:
        return raw
    return hashlib.sha256(raw).digest()


def _encode(payload, lifetime):
    now = datetime.now(timezone.utc)
    body = {**payload, "iat": now, "exp": now + lifetime, "iss": "melen-studio"}
    return jwt.encode(body, _signing_key(), algorithm="HS256")


def decode(token):
    return jwt.decode(
        token,
        _signing_key(),
        algorithms=["HS256"],
        issuer="melen-studio",
        leeway=10,
        options={"require": ["exp", "iat", "sub", "typ"]},
    )


def issue_session(user):
    access = _encode({"sub": str(user.pk), "typ": "access"}, timedelta(minutes=settings.JWT_ACCESS_MINUTES))
    jti = secrets.token_urlsafe(24)
    refresh = _encode(
        {"sub": str(user.pk), "typ": "refresh", "jti": jti},
        timedelta(days=settings.JWT_REFRESH_DAYS),
    )
    RefreshToken.objects.create(
        user=user,
        jti=jti,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_DAYS),
    )
    return access, refresh


def issue_challenge(user):
    jti = secrets.token_urlsafe(24)
    token = _encode(
        {"sub": str(user.pk), "typ": "mfa", "jti": jti},
        timedelta(minutes=settings.JWT_CHALLENGE_MINUTES),
    )
    LoginChallenge.objects.create(
        user=user,
        jti=jti,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_CHALLENGE_MINUTES),
    )
    return token


def user_from_access(header):
    if not header or not header.startswith("Bearer "):
        return None
    try:
        payload = decode(header.removeprefix("Bearer ").strip())
    except jwt.InvalidTokenError:
        return None
    if payload.get("typ") != "access":
        return None
    return User.objects.filter(pk=payload["sub"], is_active=True).first()


def _matches(stored, payload):
    return stored is not None and stored.user.is_active and str(stored.user.pk) == str(payload["sub"])


def consume_refresh(token):
    try:
        payload = decode(token)
    except jwt.InvalidTokenError:
        return None
    if payload.get("typ") != "refresh" or not payload.get("jti"):
        return None
    now = datetime.now(timezone.utc)
    stored = RefreshToken.objects.filter(jti=payload["jti"], revoked_at__isnull=True, expires_at__gt=now).select_related("user").first()
    if not _matches(stored, payload):
        return None
    stored.revoked_at = now
    stored.save(update_fields=["revoked_at"])
    return stored.user


def lookup_challenge(token):
    try:
        payload = decode(token)
    except jwt.InvalidTokenError:
        return None
    if payload.get("typ") != "mfa" or not payload.get("jti"):
        return None
    now = datetime.now(timezone.utc)
    stored = LoginChallenge.objects.filter(jti=payload["jti"], used_at__isnull=True, expires_at__gt=now).select_related("user").first()
    if not _matches(stored, payload):
        return None
    return stored


def mark_challenge_used(stored):
    stored.used_at = datetime.now(timezone.utc)
    stored.save(update_fields=["used_at"])
