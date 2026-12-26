from django.contrib import admin
from .forms import ProductForm, ProductReleaseForm
from .models import Product, Order, OrderItem, Entitlement, Donation, PlayerProfile, GameComment
admin.site.site_header = "Melen Studio â€” Gestion du studio"
from .models import ProductRelease
class ProductReleaseInline(admin.StackedInline):
    model = ProductRelease
    form = ProductReleaseForm
    extra = 0
    fields = ("version","channel","platform","file","r2_key","notes","published")
    show_change_link = True

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm
    list_display = ("title","kind","price","published")
    list_filter = ("kind","published")
    search_fields = ("title","category")
    prepopulated_fields = {"slug":("title",)}
    inlines = [ProductReleaseInline]
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id","user","total","status","created_at")
    inlines = [OrderItemInline]
admin.site.register(Entitlement)
admin.site.register(Donation)
@admin.register(ProductRelease)
class ProductReleaseAdmin(admin.ModelAdmin):
    form = ProductReleaseForm
    list_display = ("product","version","channel","platform","published","created_at")
    list_filter = ("channel","platform","published","created_at")
    search_fields = ("product__title","version")
    list_select_related = ("product",)
    autocomplete_fields = ("product",)
    readonly_fields = ("created_at",)

@admin.register(PlayerProfile)
class PlayerProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "totp_enabled")
    search_fields = ("display_name", "user__email")
    fields = ("user", "display_name", "avatar", "totp_enabled")

@admin.register(GameComment)
class GameCommentAdmin(admin.ModelAdmin):
    list_display = ("product","user","visible","created_at")
    list_filter = ("visible","created_at")
    search_fields = ("product__title","user__email","body")
    readonly_fields = ("created_at","updated_at")
