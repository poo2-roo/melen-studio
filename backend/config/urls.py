import os

from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import path
from django.views.static import serve
from store.community_views import profile_view, update_profile, comments_view, comment_submit
from store.views import catalog
from store.library_views import library_view, acquire_free_product
from store.order_views import orders_view, create_order, owned_download_link
from store.downloads import download_demo, download_free_game
from store.auth_views import confirm_2fa, disable_2fa, login, logout, me, refresh, register, setup_2fa, verify_2fa
def storefront_home(request):
    storefront_url = os.environ.get("STOREFRONT_URL", "").strip()
    if storefront_url:
        return redirect(storefront_url)
    if settings.DEBUG:
        return redirect("http://localhost:3000/")
    return JsonResponse({"service": "Melen Studio API", "status": "ok"})

urlpatterns = [
    path("", storefront_home, name="storefront-home"),
    path("admin/", admin.site.urls),
    path("api/community/profile/", profile_view),
    path("api/community/profile/update/", update_profile),
    path("api/community/games/comments/submit/", comment_submit),
    path("api/community/games/<slug:slug>/comments/", comments_view),
    path("api/catalog/", catalog),
    path("api/library/", library_view),
    path("api/library/add/", acquire_free_product),
    path("api/orders/", orders_view),
    path("api/orders/create/", create_order),
    path("api/library/download/<slug:slug>/", owned_download_link),
    path("api/games/<slug:slug>/demo/", download_demo),
    path("api/games/<slug:slug>/download/", download_free_game),
    path("api/auth/register/", register),
    path("api/auth/login/", login),
    path("api/auth/verify/", verify_2fa),
    path("api/auth/refresh/", refresh),
    path("api/auth/logout/", logout),
    path("api/auth/me/", me),
    path("api/auth/2fa/setup/", setup_2fa),
    path("api/auth/2fa/confirm/", confirm_2fa),
    path("api/auth/2fa/disable/", disable_2fa),
]

if settings.DEBUG:
    urlpatterns += [path("media/<path:path>", serve, {"document_root": settings.BASE_DIR / "public_media"})]
