import json
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from .auth_views import _post, _require_user
from .models import Entitlement, Order, OrderItem, Product, ProductRelease

def order_data(order):
    return {
        "id": order.pk, "status": order.status, "total": str(order.total),
        "created_at": order.created_at.isoformat(),
        "items": [{"title": item.product.title, "price": str(item.price)} for item in order.items.all()],
    }

def orders_view(request):
    if request.method != "GET":
        return JsonResponse({"error": "Méthode non autorisée."}, status=405)
    user, error = _require_user(request)
    if error:
        return error
    orders = Order.objects.filter(user=user).prefetch_related("items__product").order_by("-created_at")[:50]
    return JsonResponse({"orders": [order_data(order) for order in orders]})

@_post
def create_order(request):
    user, error = _require_user(request)
    if error:
        return error
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Données invalides."}, status=400)
    slugs = data.get("products") if isinstance(data, dict) else None
    if not isinstance(slugs, list) or not 1 <= len(slugs) <= 50 or any(not isinstance(s, str) for s in slugs):
        return JsonResponse({"error": "Panier invalide."}, status=400)
    slugs = list(dict.fromkeys(slugs))
    with transaction.atomic():
        products = list(Product.objects.filter(slug__in=slugs, published=True, price__gt=0))
        if len(products) != len(slugs):
            return JsonResponse({"error": "Un produit du panier est indisponible ou gratuit."}, status=400)
        if Entitlement.objects.filter(user=user, product__in=products).exists():
            return JsonResponse({"error": "Un produit du panier est déjà possédé."}, status=409)
        total = sum((p.price for p in products), Decimal("0.00"))
        order = Order.objects.create(user=user, total=total, status="pending")
        OrderItem.objects.bulk_create([OrderItem(order=order, product=p, price=p.price) for p in products])
    return JsonResponse({"order": order_data(order)}, status=201)

def owned_download_link(request, slug):
    if request.method != "GET":
        return JsonResponse({"error": "Méthode non autorisée."}, status=405)
    user, error = _require_user(request)
    if error:
        return error
    entitlement = Entitlement.objects.filter(user=user, product__slug=slug, product__published=True).select_related("product").first()
    if not entitlement:
        return JsonResponse({"error": "Produit absent de votre bibliothèque."}, status=404)
    releases = entitlement.product.releases.filter(channel=ProductRelease.Channel.FULL, published=True)
    platform = request.GET.get("platform")
    if platform:
        releases = releases.filter(platform=platform)
    release = releases.order_by("-created_at").first()
    if not release or not release.file:
        return JsonResponse({"error": "Aucune version complète publiée."}, status=404)
    if not settings.R2_BUCKET_NAME:
        return JsonResponse({"error": "R2 doit être configuré pour ce téléchargement."}, status=503)
    return JsonResponse({"url": release.file.url})
