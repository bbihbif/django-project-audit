from django.contrib.auth.models import User
from rest_framework import serializers

from .models import CartItem, Order, Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "category",
            "icon",
            "background",
            "original_price",
            "sale_price",
            "total_stock",
            "stock",
            "specs",
            "description",
            "sale_ends_at",
            "created_at",
        ]


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(source="product", queryset=Product.objects.all(), write_only=True)

    class Meta:
        model = CartItem
        fields = ["id", "product", "product_id", "quantity", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        return value


class OrderSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "product",
            "quantity",
            "unit_price",
            "total",
            "customer_name",
            "customer_email",
            "delivery_address",
            "payment_method",
            "payment_reference",
            "payment_status",
            "remaining_stock",
            "created_at",
        ]
        read_only_fields = fields


class SignupSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=160)
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value.lower()


class CartAddSerializer(serializers.Serializer):
    productId = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class CheckoutSerializer(serializers.Serializer):
    productId = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)
    customer = serializers.DictField()
    payment = serializers.DictField()

    def validate(self, attrs):
        customer = attrs["customer"]
        payment = attrs["payment"]
        if not customer.get("name") or not customer.get("email") or not customer.get("address"):
            raise serializers.ValidationError("Delivery name, email, and address are required.")
        if len((payment.get("reference") or "").strip()) < 4:
            raise serializers.ValidationError("Payment reference must be at least 4 characters.")
        return attrs


class TimerControlSerializer(serializers.Serializer):
    productId = serializers.IntegerField(required=False)
    minutes = serializers.IntegerField(min_value=1, max_value=1440, default=180)
    mode = serializers.ChoiceField(choices=["extend", "reset"], default="extend")
