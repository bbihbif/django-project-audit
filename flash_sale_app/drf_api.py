from datetime import timedelta

from django.contrib.auth import login
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CartItem, Order, Product
from .serializers import CartAddSerializer, CartItemSerializer, CheckoutSerializer, OrderSerializer, ProductSerializer, SignupSerializer, TimerControlSerializer
from .views import _cart_payload, _ensure_products, _order_payload, _product_payload, _user_payload, _username_from_name


class FlashSaleStateAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        _ensure_products()
        orders = []
        if request.user.is_authenticated:
            orders = [_order_payload(order) for order in Order.objects.select_related("product").filter(user=request.user)[:25]]
        return Response(
            {
                "products": [_product_payload(product) for product in Product.objects.all()],
                "user": _user_payload(request.user),
                "cart": _cart_payload(request.user),
                "orders": orders,
            }
        )


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = ProductSerializer
    queryset = Product.objects.all()

    def list(self, request, *args, **kwargs):
        _ensure_products()
        return super().list(request, *args, **kwargs)


class CartItemViewSet(viewsets.ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.select_related("product").filter(user=self.request.user)

    def perform_create(self, serializer):
        product = serializer.validated_data["product"]
        quantity = min(product.stock, serializer.validated_data.get("quantity") or 1)
        item, _ = CartItem.objects.update_or_create(
            user=self.request.user,
            product=product,
            defaults={"quantity": quantity},
        )
        serializer.instance = item


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.select_related("product").filter(user=self.request.user)


class SignupAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        name = serializer.validated_data["name"].strip()
        email = serializer.validated_data["email"]
        first_name, _, last_name = name.partition(" ")
        user = User.objects.create_user(
            username=_username_from_name(name, email),
            email=email,
            password=serializer.validated_data["password"],
            first_name=first_name,
            last_name=last_name,
        )
        login(request, user)
        return Response({"user": _user_payload(user)}, status=status.HTTP_201_CREATED)


class CartAddAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CartAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = get_object_or_404(Product, pk=serializer.validated_data["productId"])
        if product.stock <= 0:
            return Response({"detail": "This product is sold out."}, status=status.HTTP_400_BAD_REQUEST)
        item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        quantity = serializer.validated_data["quantity"]
        item.quantity = min(product.stock, quantity if created else item.quantity + quantity)
        item.save(update_fields=["quantity", "updated_at"])
        return Response({"cart": _cart_payload(request.user)})


class CheckoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        customer = data["customer"]
        payment = data["payment"]

        with transaction.atomic():
            try:
                product = Product.objects.select_for_update().get(pk=data["productId"])
            except Product.DoesNotExist:
                return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
            if product.stock <= 0:
                return Response({"detail": "Item sold out during checkout. Another buyer got there first."}, status=status.HTTP_409_CONFLICT)
            if product.stock < data["quantity"]:
                return Response({"detail": f"Only {product.stock} item(s) remaining. Please reduce your quantity."}, status=status.HTTP_409_CONFLICT)
            product.stock = F("stock") - data["quantity"]
            product.save(update_fields=["stock"])
            product.refresh_from_db()
            order = Order.objects.create(
                user=request.user,
                product=product,
                quantity=data["quantity"],
                unit_price=product.sale_price,
                total=product.sale_price * data["quantity"],
                customer_name=customer["name"],
                customer_email=customer["email"],
                delivery_address=customer["address"],
                payment_method=payment.get("method") or "card",
                payment_reference=payment["reference"],
                remaining_stock=product.stock,
            )
            CartItem.objects.filter(user=request.user, product=product).delete()
        return Response({"order": _order_payload(order), "products": [_product_payload(item) for item in Product.objects.all()], "cart": _cart_payload(request.user)})


class TimerControlAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        _ensure_products()
        serializer = TimerControlSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        products = Product.objects.filter(pk=data.get("productId")) if data.get("productId") else Product.objects.all()
        if not products.exists():
            return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
        now = timezone.now()
        for product in products:
            if data["mode"] == "reset":
                product.sale_ends_at = now + timedelta(minutes=data["minutes"])
            else:
                anchor = product.sale_ends_at if product.sale_ends_at > now else now
                product.sale_ends_at = anchor + timedelta(minutes=data["minutes"])
            product.save(update_fields=["sale_ends_at"])
        return Response({"products": [_product_payload(product) for product in Product.objects.all()], "message": "Sale timer updated."})
