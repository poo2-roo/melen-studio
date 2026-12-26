from django import template
from django.db.models import Sum
from django.conf import settings
from store.models import Product, Order, Donation, ProductRelease, Entitlement, GameComment
register = template.Library()

@register.simple_tag
def studio_dashboard(user):
    products = Product.objects.all() if user.has_perm("store.view_product") else Product.objects.none()
    orders = Order.objects.all() if user.has_perm("store.view_order") else Order.objects.none()
    donations = Donation.objects.all() if user.has_perm("store.view_donation") else Donation.objects.none()
    return {
        "products": products.count(),
        "published": products.filter(published=True).count(),
        "orders": orders.count(),
        "pending": orders.filter(status="pending").count(),
        "revenue": orders.filter(status="paid").aggregate(value=Sum("total"))["value"] or 0,
        "donations": donations.filter(status="paid").aggregate(value=Sum("amount"))["value"] or 0,
        "possessions": Entitlement.objects.count() if user.has_perm("store.view_entitlement") else 0,
        "visible_comments": GameComment.objects.filter(visible=True).count() if user.has_perm("store.view_gamecomment") else 0,
        "recent_comments": GameComment.objects.select_related("product", "user").order_by("-created_at")[:5] if user.has_perm("store.view_gamecomment") else [],
        "storage_label": "Cloudflare R2" if settings.R2_BUCKET_NAME else "Stockage local",
        "recent_releases": ProductRelease.objects.select_related("product").order_by("-created_at")[:5] if user.has_perm("store.view_productrelease") else [],
        "recent_products": products.order_by("-id")[:6],
        "recent_orders": orders.select_related("user").order_by("-created_at")[:5],
    }
