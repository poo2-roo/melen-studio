from django.conf import settings
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from .models import Product, ProductRelease

def download_demo(request, slug):
    if request.method != "GET":
        raise Http404
    product = get_object_or_404(Product, slug=slug, kind=Product.Kind.GAME, published=True)
    releases = product.releases.filter(channel=ProductRelease.Channel.DEMO, published=True)
    platform = request.GET.get("platform")
    if platform:
        releases = releases.filter(platform=platform)
    release = releases.order_by("-created_at").first()
    if not release or not release.file:
        raise Http404
    if settings.R2_BUCKET_NAME:
        return redirect(release.file.url)
    try:
        return FileResponse(release.file.open("rb"), as_attachment=True, filename=release.file.name.rsplit("/",1)[-1])
    except FileNotFoundError:
        raise Http404
