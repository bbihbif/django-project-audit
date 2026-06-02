from django.conf import settings
from django.db import models
from django.utils import timezone


class Product(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=60)
    icon = models.CharField(max_length=24, blank=True, default="")
    background = models.CharField(max_length=20, default="#DBEAFE")
    original_price = models.PositiveIntegerField()
    sale_price = models.PositiveIntegerField()
    total_stock = models.PositiveIntegerField()
    stock = models.PositiveIntegerField()
    specs = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True)
    sale_ends_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="flash_cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="cart_items")
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "product")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.user} - {self.product} x {self.quantity}"


class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="flash_orders")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="orders")
    quantity = models.PositiveIntegerField()
    unit_price = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    customer_name = models.CharField(max_length=160)
    customer_email = models.EmailField()
    delivery_address = models.CharField(max_length=255)
    payment_method = models.CharField(max_length=40)
    payment_reference = models.CharField(max_length=120)
    payment_status = models.CharField(max_length=20, default="paid")
    remaining_stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"FSO-{self.id:08d}"
