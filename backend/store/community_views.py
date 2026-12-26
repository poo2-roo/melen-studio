import json
from io import BytesIO
from uuid import uuid4
from PIL import Image, ImageOps
from django import forms
from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .auth_views import _post, _profile, _require_user
from .models import GameComment, Product

class ProfileForm(forms.Form):
    display_name = forms.CharField(min_length=2, max_length=80)
    avatar = forms.ImageField(required=False)

    def clean_avatar(self):
        image = self.cleaned_data.get("avatar")
        if image and image.size > 3 * 1024 * 1024:
            raise forms.ValidationError("La photo ne doit pas dépasser 3 Mo.")
        return image

def profile_data(profile):
    return {"name": profile.display_name, "avatar": profile.avatar.url if profile.avatar else None}

def profile_view(request):
    user, error = _require_user(request)
    if error:
        return error
    if request.method == "GET":
        return JsonResponse(profile_data(_profile(user)))
    return JsonResponse({"error": "Méthode non autorisée."}, status=405)

@_post
def update_profile(request):
    user, error = _require_user(request)
    if error:
        return error
    form = ProfileForm(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({"error": " ".join(str(e) for errors in form.errors.values() for e in errors)}, status=400)
    profile = _profile(user)
    profile.display_name = form.cleaned_data["display_name"]
    avatar = form.cleaned_data.get("avatar")
    if avatar:
        image = ImageOps.exif_transpose(Image.open(avatar))
        image.thumbnail((512, 512))
        output = BytesIO()
        image.convert("RGB").save(output, format="WEBP", quality=85)
        profile.avatar.save(f"{user.pk}/{uuid4().hex}.webp", ContentFile(output.getvalue()), save=False)
    profile.save()
    return JsonResponse(profile_data(profile))

def comment_data(comment, viewer=None):
    profile = _profile(comment.user)
    return {
        "id": comment.pk, "body": comment.body, "author": profile.display_name if profile.display_name and profile.display_name != comment.user.email else "Joueur",
        "avatar": profile.avatar.url if profile.avatar else None,
        "created_at": comment.created_at.isoformat(), "mine": bool(viewer and viewer.pk == comment.user_id),
    }

def comments_view(request, slug):
    game = get_object_or_404(Product, slug=slug, kind=Product.Kind.GAME, published=True)
    if request.method == "GET":
        viewer = None
        if request.headers.get("Authorization"):
            viewer, _ = _require_user(request)
        comments = game.comments.filter(visible=True).select_related("user", "user__player_profile")[:100]
        return JsonResponse({"comments": [comment_data(c, viewer) for c in comments]})
    return JsonResponse({"error": "Méthode non autorisée."}, status=405)

@_post
def comment_submit(request):
    game = get_object_or_404(Product, slug=request.GET.get("slug", ""), kind=Product.Kind.GAME, published=True)
    return write_comment(request, game)

def write_comment(request, game):
    user, error = _require_user(request)
    if error:
        return error
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Données invalides."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"error": "Données invalides."}, status=400)
    if data.get("action") == "delete":
        GameComment.objects.filter(product=game, user=user).delete()
        return JsonResponse({"ok": True})
    body = data.get("body", "")
    if not isinstance(body, str) or not 1 <= len(body.strip()) <= 2000:
        return JsonResponse({"error": "Le commentaire doit contenir entre 1 et 2 000 caractères."}, status=400)
    comment, _ = GameComment.objects.update_or_create(product=game, user=user, defaults={"body": body.strip()})
    return JsonResponse({"comment": comment_data(comment, user), "visible": comment.visible})
