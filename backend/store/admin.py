from django.contrib import admin, messages
from django.db import transaction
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
    readonly_fields = ("product", "price")
    can_delete = False
    def has_add_permission(self, request, obj=None):
        return False
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id","user","total","status","created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "user__email", "items__product__title")
    list_select_related = ("user",)
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    inlines = [OrderItemInline]
    readonly_fields = ("user","total","status","provider_reference","created_at")
    actions = ["confirm_external_payment"]
    def has_add_permission(self, request):
        return False

    @admin.action(description="Confirmer un paiement reçu hors ligne et attribuer les produits")
    def confirm_external_payment(self, request, queryset):
        count = 0
        with transaction.atomic():
            for order in queryset.select_for_update().filter(status="pending"):
                for item in order.items.all():
                    Entitlement.objects.get_or_create(user=order.user, product=item.product)
                order.status = "paid"
                order.save(update_fields=["status"])
                count += 1
        self.message_user(request, f"{count} commande(s) confirmée(s).", messages.SUCCESS)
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
