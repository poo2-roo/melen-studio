from pathlib import PurePosixPath
from django import forms
from django.conf import settings
from django.core.files.storage import storages
from .models import Product, ProductRelease

def validate_r2_key(key, image=False):
    key = key.strip()
    if not key or len(key) > 500 or key.startswith("/") or ".." in PurePosixPath(key).parts:
        raise forms.ValidationError("Indiquez une clé R2 valide, sans nom de bucket.")
    if image and PurePosixPath(key).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}:
        raise forms.ValidationError("La clé doit désigner une image.")
    if not settings.R2_BUCKET_NAME:
        raise forms.ValidationError("R2 n’est pas configuré pour ce serveur Django.")
    try:
        exists = storages["releases"].exists(key)
    except Exception:
        raise forms.ValidationError("Impossible de joindre R2 pour vérifier cet objet.")
    if not exists:
        raise forms.ValidationError("Objet introuvable dans le bucket R2 configuré.")
    return key

class ProductForm(forms.ModelForm):
    cover_r2_key = forms.CharField(required=False, label="Image déjà dans R2",
        help_text="Clé exacte, par exemple covers/domple.jpg, sans le nom du bucket.")
    class Meta:
        model = Product
        fields = "__all__"
    def clean_cover_r2_key(self):
        key = self.cleaned_data["cover_r2_key"]
        return validate_r2_key(key, image=True) if key else ""
    def clean(self):
        data = super().clean()
        key = data.get("cover_r2_key")
        if key:
            if self.files.get(self.add_prefix("cover")):
                self.add_error("cover_r2_key", "Choisissez un envoi ou une référence R2.")
            else:
                data["cover"] = key
        return data

class ProductReleaseForm(forms.ModelForm):
    r2_key = forms.CharField(required=False, label="Fichier déjà dans R2",
        help_text="Clé exacte, par exemple domple/demo.zip, sans le nom du bucket.")
    class Meta:
        model = ProductRelease
        fields = "__all__"
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["file"].required = False
    def clean_r2_key(self):
        key = self.cleaned_data["r2_key"]
        return validate_r2_key(key) if key else ""
    def clean(self):
        data = super().clean()
        key = data.get("r2_key")
        uploaded = self.files.get(self.add_prefix("file"))
        if key and uploaded:
            self.add_error("r2_key", "Choisissez un envoi ou une référence R2.")
        elif key:
            data["file"] = key
        elif not data.get("file"):
            self.add_error("file", "Ajoutez un fichier ou indiquez une clé R2.")
        return data
