import base64
import hashlib
import io
import json
import secrets
from datetime import datetime, timezone

import pyotp
import qrcode
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import PlayerProfile, RecoveryCode
from .tokens import consume_refresh, issue_challenge, issue_session, lookup_challenge, mark_challenge_used, user_from_access

User = get_user_model()
_DUMMY_HASH = None
LOCK_LIMIT = 8
LOCK_SECONDS = 900
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _dummy_hash():
    global _DUMMY_HASH
    if _DUMMY_HASH is None:
        _DUMMY_HASH = make_password("not-a-real-password")
    return _DUMMY_HASH


def _json(request):
    if request.content_type and "application/json" not in request.content_type:
        return None, JsonResponse({"error": "Le corps doit être du JSON."}, status=415)
    try:
        data = json.loads(request.body.decode() or "{}")
    except json.JSONDecodeError:
        return None, JsonResponse({"error": "JSON invalide."}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "JSON invalide."}, status=400)
    return data, None


def _text(data, key, limit):
    value = data.get(key, "")
    if not isinstance(value, str):
        return ""
    return value.strip()[:limit]


def _email(data):
    value = _text(data, "email", 150).lower()
    if "@" not in value or value.startswith("@") or value.endswith("@") or " " in value:
        return ""
    local, _, domain = value.partition("@")
    if not local or "." not in domain:
        return ""
    return value


def _profile(user):
    profile, _ = PlayerProfile.objects.get_or_create(
        user=user,
        defaults={"display_name": (user.email or user.get_username())[:80]},
    )
    return profile


def _public(user):
    profile = _profile(user)
    return {"email": user.email, "name": profile.display_name, "totp_enabled": bool(profile.totp_enabled and profile.totp_secret)}


def _tokens(user):
    access, refresh = issue_session(user)
    return {"access": access, "refresh": refresh, "user": _public(user)}


def _locked(email):
    return cache.get(f"auth-fail:{email}", 0) >= LOCK_LIMIT


def _fail(email):
    key = f"auth-fail:{email}"
    cache.set(key, cache.get(key, 0) + 1, LOCK_SECONDS)


def _clear(email):
    cache.delete(f"auth-fail:{email}")


def _normalize_code(code):
    return "".join(ch for ch in code.upper() if ch.isalnum())


def _code_digest(code):
    return hashlib.sha256(_normalize_code(code).encode()).hexdigest()


def _totp_ok(profile, code):
    normalized = _normalize_code(code)
    if len(normalized) != 6 or not normalized.isdigit() or not profile.totp_secret:
        return False
    return pyotp.TOTP(profile.totp_secret).verify(normalized, valid_window=1)


def _recovery_ok(user, code):
    normalized = _normalize_code(code)
    if len(normalized) != 8:
        return False
    digest = _code_digest(code)
    row = RecoveryCode.objects.filter(user=user, digest=digest, used_at__isnull=True).first()
    if row is None:
        return False
    row.used_at = datetime.now(timezone.utc)
    row.save(update_fields=["used_at"])
    return True


def _second_factor(user, profile, code):
    if _totp_ok(profile, code):
        return True
    return _recovery_ok(user, code)


def _require_user(request):
    user = user_from_access(request.headers.get("Authorization", ""))
    if user is None:
        return None, JsonResponse({"error": "Authentification requise."}, status=401)
    return user, None


def _post(view):
    @csrf_exempt
    def wrapped(request):
        if request.method != "POST":
            return JsonResponse({"error": "Méthode non autorisée."}, status=405)
        return view(request)
    return wrapped


@_post
def register(request):
    data, error = _json(request)
    if error:
        return error
    email = _email(data)
    name = _text(data, "name", 80)
    password = data.get("password", "")
    if not email:
        return JsonResponse({"error": "Indiquez une adresse e-mail valide."}, status=400)
    if len(name) < 2:
        return JsonResponse({"error": "Indiquez un nom de joueur d’au moins 2 caractères."}, status=400)
    if not isinstance(password, str) or not password or len(password) > 128:
        return JsonResponse({"error": "Indiquez un mot de passe."}, status=400)
    candidate = User(username=email, email=email, first_name=name[:150])
    try:
        validate_password(password, candidate)
    except ValidationError as exc:
        return JsonResponse({"error": " ".join(exc.messages)}, status=400)
    try:
        with transaction.atomic():
            user = User.objects.create_user(username=email, email=email, password=password)
            PlayerProfile.objects.create(user=user, display_name=name)
            payload = _tokens(user)
    except IntegrityError:
        return JsonResponse({"error": "Un compte existe déjà avec cette adresse."}, status=409)
    return JsonResponse(payload, status=201)


@_post
def login(request):
    data, error = _json(request)
    if error:
        return error
    email = _email(data)
    password = data.get("password", "")
    if not email or not isinstance(password, str) or not password:
        return JsonResponse({"error": "Indiquez votre e-mail et votre mot de passe."}, status=400)
    if _locked(email):
        return JsonResponse({"error": "Trop de tentatives. Réessayez dans quelques minutes."}, status=429)
    user = User.objects.filter(email__iexact=email).first()
    if user is None or not user.check_password(password):
        if user is None:
            check_password(password, _dummy_hash())
        _fail(email)
        return JsonResponse({"error": "Identifiants incorrects."}, status=401)
    if not user.is_active:
        return JsonResponse({"error": "Ce compte est désactivé."}, status=403)
    _clear(email)
    profile = _profile(user)
    if profile.totp_enabled and profile.totp_secret:
        return JsonResponse({"mfa_required": True, "challenge": issue_challenge(user)})
    return JsonResponse(_tokens(user))


@_post
def verify_2fa(request):
    data, error = _json(request)
    if error:
        return error
    challenge = data.get("challenge", "")
    code = data.get("code", "")
    if not isinstance(challenge, str) or not isinstance(code, str) or not challenge or not code:
        return JsonResponse({"error": "Indiquez le code de vérification."}, status=400)
    stored = lookup_challenge(challenge)
    if stored is None or cache.get(f"mfa:{stored.jti}", 0) >= 5:
        if stored is not None:
            mark_challenge_used(stored)
        return JsonResponse({"error": "La vérification a expiré. Reconnectez-vous."}, status=401)
    user = stored.user
    profile = _profile(user)
    if not _second_factor(user, profile, code):
        attempts = cache.get(f"mfa:{stored.jti}", 0) + 1
        cache.set(f"mfa:{stored.jti}", attempts, 300)
        if attempts >= 5:
            mark_challenge_used(stored)
        return JsonResponse({"error": "Code de vérification incorrect."}, status=401)
    mark_challenge_used(stored)
    return JsonResponse(_tokens(user))


@_post
def refresh(request):
    data, error = _json(request)
    if error:
        return error
    token = data.get("refresh", "")
    if not isinstance(token, str) or not token:
        return JsonResponse({"error": "Jeton de rafraîchissement manquant."}, status=400)
    user = consume_refresh(token)
    if user is None:
        return JsonResponse({"error": "Session expirée. Reconnectez-vous."}, status=401)
    return JsonResponse(_tokens(user))


@_post
def logout(request):
    data, error = _json(request)
    if error:
        return error
    token = data.get("refresh", "")
    if isinstance(token, str) and token:
        consume_refresh(token)
    return JsonResponse({"ok": True})


@csrf_exempt
def me(request):
    if request.method != "GET":
        return JsonResponse({"error": "Méthode non autorisée."}, status=405)
    user, error = _require_user(request)
    if error:
        return error
    return JsonResponse({"user": _public(user)})


@_post
def setup_2fa(request):
    user, error = _require_user(request)
    if error:
        return error
    profile = _profile(user)
    if profile.totp_enabled:
        return JsonResponse({"error": "La double authentification est déjà active."}, status=409)
    secret = pyotp.random_base32()
    profile.totp_secret = secret
    profile.totp_enabled = False
    profile.save(update_fields=["totp_secret", "totp_enabled"])
    uri = pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="Melen Studio")
    image = qrcode.make(uri)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return JsonResponse({
        "secret": secret,
        "otpauth_uri": uri,
        "qr_png": base64.b64encode(buffer.getvalue()).decode(),
    })


def _fresh_recovery_codes(user):
    RecoveryCode.objects.filter(user=user).delete()
    plain = []
    rows = []
    for _ in range(8):
        raw = "".join(secrets.choice(CODE_ALPHABET) for _ in range(8))
        code = f"{raw[:4]}-{raw[4:]}"
        plain.append(code)
        rows.append(RecoveryCode(user=user, digest=_code_digest(code)))
    RecoveryCode.objects.bulk_create(rows)
    return plain


@_post
def confirm_2fa(request):
    user, error = _require_user(request)
    if error:
        return error
    data, error = _json(request)
    if error:
        return error
    profile = _profile(user)
    code = data.get("code", "")
    if profile.totp_enabled:
        return JsonResponse({"error": "La double authentification est déjà active."}, status=409)
    if not isinstance(code, str) or not _totp_ok(profile, code):
        return JsonResponse({"error": "Code de vérification incorrect."}, status=400)
    profile.totp_enabled = True
    profile.save(update_fields=["totp_enabled"])
    return JsonResponse({"user": _public(user), "recovery_codes": _fresh_recovery_codes(user)})


@_post
def disable_2fa(request):
    user, error = _require_user(request)
    if error:
        return error
    data, error = _json(request)
    if error:
        return error
    password = data.get("password", "")
    code = data.get("code", "")
    if not isinstance(password, str) or not user.check_password(password):
        return JsonResponse({"error": "Mot de passe incorrect."}, status=401)
    profile = _profile(user)
    if not profile.totp_enabled:
        return JsonResponse({"error": "La double authentification n’est pas active."}, status=400)
    if not isinstance(code, str) or not _second_factor(user, profile, code):
        return JsonResponse({"error": "Code de vérification incorrect."}, status=401)
    profile.totp_secret = ""
    profile.totp_enabled = False
    profile.save(update_fields=["totp_secret", "totp_enabled"])
    RecoveryCode.objects.filter(user=user).delete()
    return JsonResponse({"user": _public(user)})
