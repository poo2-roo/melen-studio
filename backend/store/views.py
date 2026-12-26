from django.db.models import Prefetch
from django.http import JsonResponse
from .models import Product, ProductRelease

def catalog(request):
    if request.method != "GET":
        return JsonResponse({"error":"Method not allowed"},status=405)
    products = Product.objects.filter(published=True).order_by("id").prefetch_related(
        Prefetch("releases", queryset=ProductRelease.objects.filter(published=True).order_by("-created_at"),
                 to_attr="published_releases")
    )
    data = [{
        "id":p.slug,"title":p.title,"kind":p.kind,"category":p.category,
        "price":float(p.price),"art":p.art,"description":p.description,"rating":p.rating,
        "cover_url":p.cover.url if p.cover else None,
        "releases":[{"version":r.version,"channel":r.channel,"platform":r.platform,"notes":r.notes}
                    for r in p.published_releases]
    } for p in products]
    return JsonResponse(data,safe=False)
