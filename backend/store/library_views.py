import json
from django.http import JsonResponse
from .auth_views import _post, _require_user
from .models import Entitlement, Product

def library_view(request):
    if request.method != "GET":
        return JsonResponse({"error": "Méthode non autorisée."}, status=405)
    user, error = _require_user(request)
    if error:
        return error
    ids = list(Entitlement.objects.filter(user=user).values_list("product__slug", flat=True))
    return JsonResponse({"product_ids": ids})

@_post
def acquire_free_product(request):
    user, error = _require_user(request)
    if error:
        return error
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Données invalides."}, status=400)
    slug = data.get("product") if isinstance(data, dict) else None
    if not isinstance(slug, str):
        return JsonResponse({"error": "Produit invalide."}, status=400)
    product = Product.objects.filter(slug=slug, published=True, price=0).first()
    if not product:
        return JsonResponse({"error": "Ce produit gratuit est introuvable."}, status=404)
    Entitlement.objects.get_or_create(user=user, product=product)
    return JsonResponse({"product": product.slug})
