from django.db import models
from django.conf import settings
from .avatar_storage import avatar_storage
class Product(models.Model):
    class Kind(models.TextChoices):
        GAME = "Jeu", "Jeu"
        ASSET = "Asset", "Asset"
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=160)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    category = models.CharField(max_length=120)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    art = models.CharField(max_length=40, default="moss")
    cover = models.ImageField(storage=avatar_storage, upload_to="covers/", max_length=500, blank=True, verbose_name="Image de couverture")
    description = models.TextField()
    rating = models.CharField(max_length=8, default="—")
    published = models.BooleanField(default=False)
    def __str__(self): return self.title
class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=24, default="pending")
    provider_reference = models.CharField(max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=10, decimal_places=2)
class Entitlement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["user","product"],name="unique_entitlement")]
class Donation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=24, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

from .storage import release_storage, release_path

class ProductRelease(models.Model):
    class Channel(models.TextChoices):
        FULL = "full", "Version complète"
        DEMO = "demo", "Démo"
    class Platform(models.TextChoices):
        WINDOWS = "windows", "Windows"
        LINUX = "linux", "Linux"
        MAC = "mac", "macOS"
        UNIVERSAL = "universal", "Multiplateforme"
        OTHER = "other", "Autre"
    product = models.ForeignKey(Product, related_name="releases", on_delete=models.CASCADE)
    version = models.CharField(max_length=40, verbose_name="Version")
    channel = models.CharField(max_length=12, choices=Channel.choices, default=Channel.FULL, verbose_name="Édition")
    platform = models.CharField(max_length=16, choices=Platform.choices, default=Platform.UNIVERSAL, verbose_name="Plateforme")
    file = models.FileField(storage=release_storage, upload_to=release_path, max_length=500, verbose_name="Fichier")
    notes = models.TextField(blank=True, verbose_name="Notes de version")
    published = models.BooleanField(default=False, verbose_name="Publié")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name = "Version de produit"
        verbose_name_plural = "Versions de produits"
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["product","version","channel","platform"], name="unique_product_release")]
    def __str__(self):
        return f"{self.product} · {self.version} · {self.get_channel_display()} · {self.get_platform_display()}"

class PlayerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="player_profile")
    display_name = models.CharField(max_length=80, verbose_name="Nom du joueur")
    avatar = models.ImageField(storage=avatar_storage, upload_to="avatars/", max_length=300, blank=True, verbose_name="Photo de profil")
    totp_secret = models.CharField(max_length=64, blank=True)
    totp_enabled = models.BooleanField(default=False, verbose_name="Double authentification")
    class Meta:
        verbose_name = "Profil joueur"
        verbose_name_plural = "Profils joueurs"
    def __str__(self):
        return self.display_name or self.user.email

class RecoveryCode(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="recovery_codes", on_delete=models.CASCADE)
    digest = models.CharField(max_length=64)
    used_at = models.DateTimeField(null=True, blank=True)

class RefreshToken(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="refresh_tokens", on_delete=models.CASCADE)
    jti = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class LoginChallenge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="login_challenges", on_delete=models.CASCADE)
    jti = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

class GameComment(models.Model):
    product = models.ForeignKey(Product, related_name="comments", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="game_comments", on_delete=models.CASCADE)
    body = models.TextField(max_length=2000, verbose_name="Commentaire")
    visible = models.BooleanField(default=True, verbose_name="Visible")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Commentaire de jeu"
        verbose_name_plural = "Commentaires de jeux"
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["product","user"], name="unique_game_comment")]
    def __str__(self):
        return f"{self.product} · {self.user}"
