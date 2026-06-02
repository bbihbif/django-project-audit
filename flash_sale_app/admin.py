from django.contrib import admin

from .models import CartItem, Order, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "sale_price", "stock", "total_stock", "sale_ends_at")
    search_fields = ("name", "category")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "quantity", "updated_at")
    search_fields = ("user__username", "user__email", "product__name")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "product", "quantity", "total", "payment_status", "created_at")
    search_fields = ("user__username", "user__email", "product__name", "payment_reference")
