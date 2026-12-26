from django.conf import settings
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from .models import Product, ProductRelease

def serve_release(release):
    if not release or not release.file:
        raise Http404
    if settings.R2_BUCKET_NAME:
        return redirect(release.file.url)
    try:
        return FileResponse(release.file.open("rb"), as_attachment=True, filename=release.file.name.rsplit("/",1)[-1])
    except FileNotFoundError:
        raise Http404

def download_demo(request, slug):
    if request.method != "GET":
        raise Http404
    product = get_object_or_404(Product, slug=slug, kind=Product.Kind.GAME, published=True)
    releases = product.releases.filter(channel=ProductRelease.Channel.DEMO, published=True)
    platform = request.GET.get("platform")
    if platform:
        releases = releases.filter(platform=platform)
    return serve_release(releases.order_by("-created_at").first())

def download_free_game(request, slug):
    if request.method != "GET":
        raise Http404
    product = get_object_or_404(Product, slug=slug, kind=Product.Kind.GAME, published=True, price=0)
    releases = product.releases.filter(channel=ProductRelease.Channel.FULL, published=True)
    platform = request.GET.get("platform")
    if platform:
        releases = releases.filter(platform=platform)
    return serve_release(releases.order_by("-created_at").first())
