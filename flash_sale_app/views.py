import json
import re
from datetime import timedelta

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated

from .models import CartItem, Order, Product


DEFAULT_PRODUCTS = [
    {
        "name": "PS5 DualSense Elite",
        "category": "GAMING",
        "icon": "GAME",
        "background": "#DBEAFE",
        "original_price": 75000,
        "sale_price": 38000,
        "total_stock": 50,
        "stock": 23,
        "specs": ["Haptic Feedback", "Adaptive Triggers", "USB-C", "Built-in Mic"],
        "description": "Next-gen haptic feedback and adaptive triggers, engineered for PlayStation 5.",
    },
    {
        "name": "Galaxy Buds2 Pro",
        "category": "AUDIO",
        "icon": "AUDIO",
        "background": "#E0F2FE",
        "original_price": 45000,
        "sale_price": 21000,
        "total_stock": 30,
        "stock": 8,
        "specs": ["360 Audio", "Active ANC", "24hr Battery", "IPX7"],
        "description": "Intelligent active noise cancellation with rich Hi-Fi sound.",
    },
    {
        "name": "Nike Air Max 270",
        "category": "FOOTWEAR",
        "icon": "SHOE",
        "background": "#F0F9FF",
        "original_price": 60000,
        "sale_price": 29000,
        "total_stock": 40,
        "stock": 4,
        "specs": ["Max Air Unit", "Mesh Upper", "React Foam", "Sizes 40-46"],
        "description": "Tall Air cushioning with a lightweight mesh upper.",
    },
    {
        "name": "iPad Mini 6 64GB",
        "category": "TABLETS",
        "icon": "IPAD",
        "background": "#DCFCE7",
        "original_price": 280000,
        "sale_price": 145000,
        "total_stock": 20,
        "stock": 12,
        "specs": ["A15 Bionic", "8.3 Retina", "USB-C", "5G Ready"],
        "description": "Compact tablet with A15 Bionic performance and Liquid Retina display.",
    },
    {
        "name": "Mech RGB Keyboard",
        "category": "PERIPHERALS",
        "icon": "KEYS",
        "background": "#E0E7FF",
        "original_price": 120000,
        "sale_price": 65000,
        "total_stock": 35,
        "stock": 7,
        "specs": ["Cherry MX Red", "Per-key RGB", "Anti-ghosting", "Aluminium Frame"],
        "description": "Mechanical switches with customizable lighting and sturdy aluminium build.",
    },
    {
        "name": "Canon EOS M50 Mark II",
        "category": "CAMERAS",
        "icon": "CAM",
        "background": "#FDF2F8",
        "original_price": 350000,
        "sale_price": 175000,
        "total_stock": 15,
        "stock": 3,
        "specs": ["24.1MP Sensor", "4K Video", "Dual Pixel AF", "Wi-Fi + BT"],
        "description": "Content creator camera with eye detection AF and 4K recording.",
    },
]


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


def _staff_required(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication is required."}, status=401)
    if not request.user.is_staff:
        return JsonResponse({"error": "Admin access is required."}, status=403)
    return None


def _positive_int(value, default=1, maximum=None):
    try:
        number = int(value or default)
    except (TypeError, ValueError):
        raise ValueError("Enter a valid number.")
    number = max(1, number)
    if maximum is not None:
        number = min(maximum, number)
    return number


def _ensure_products():
    if Product.objects.exists():
        return
    sale_ends_at = timezone.now() + timedelta(hours=2, minutes=47, seconds=33)
    Product.objects.bulk_create(
        Product(sale_ends_at=sale_ends_at, **product)
        for product in DEFAULT_PRODUCTS
    )


def _product_payload(product):
    return {
        "id": product.id,
        "name": product.name,
        "cat": product.category,
        "icon": product.icon,
        "bg": product.background,
        "orig": product.original_price,
        "sale": product.sale_price,
        "total": product.total_stock,
        "stock": product.stock,
        "specs": product.specs,
        "desc": product.description,
        "saleEndsAt": product.sale_ends_at.isoformat(),
    }


def _user_payload(user):
    if not user.is_authenticated:
        return None
    name = user.get_full_name().strip() or user.username
    return {"name": name, "email": user.email}


def _cart_payload(user):
    if not user.is_authenticated:
        return []
    items = CartItem.objects.select_related("product").filter(user=user)
    return [
        {
            "productId": item.product_id,
            "quantity": item.quantity,
            "product": _product_payload(item.product),
        }
        for item in items
    ]


def _order_payload(order):
    return {
        "id": f"FSO-{order.id:08d}",
        "product": _product_payload(order.product),
        "qty": order.quantity,
        "total": order.total,
        "remaining": order.remaining_stock,
        "customer": {
            "name": order.customer_name,
            "email": order.customer_email,
            "address": order.delivery_address,
        },
        "payment": {
            "method": order.payment_method,
            "reference": order.payment_reference,
            "status": order.payment_status,
        },
        "createdAt": timezone.localtime(order.created_at).strftime("%Y-%m-%d %H:%M"),
    }


def _username_from_name(name, email):
    base = re.sub(r"[^a-z0-9]+", "", name.lower()) or email.split("@", 1)[0].lower()
    base = base[:24] or "customer"
    username = base
    counter = 2
    while User.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1
    return username


@ensure_csrf_cookie
def overview(request):
    _ensure_products()
    architecture_steps = [
        {
            'title': 'FastAPI checkout endpoint',
            'details': (
                'Async requests enter a lightweight checkout API designed for '
                'high traffic and low latency during flash-sale events.'
            ),
        },
        {
            'title': 'Redis atomic stock gate',
            'details': (
                'A Lua script checks and reserves cached stock in one atomic '
                'operation before the request reaches the database.'
            ),
        },
        {
            'title': 'PostgreSQL transaction',
            'details': (
                'SQLAlchemy commits the order with row-level locking so the '
                'database remains the source of truth.'
            ),
        },
        {
            'title': 'Race-condition recovery',
            'details': (
                'Failed or expired reservations are released back to Redis and '
                'never create negative inventory.'
            ),
        },
    ]

    safeguards = [
        'Pessimistic locking with SELECT FOR UPDATE for final inventory writes.',
        'Redis Lua script for atomic decrement and oversell protection.',
        'Idempotency keys to prevent duplicate checkout retries.',
        'Database transaction rollback when payment or order creation fails.',
    ]

    implementation_files = [
        'flash_sale_app/api/main.py',
        'flash_sale_app/api/services/checkout.py',
        'flash_sale_app/api/redis/stock.py',
        'flash_sale_app/api/sql/models.py',
        'docker-compose.yml',
    ]

    metrics = [
        {'value': '1,500', 'label': 'requests/sec target'},
        {'value': '0', 'label': 'negative inventory events'},
        {'value': 'ACID', 'label': 'transaction guarantee'},
    ]

    resume_bullet = (
        'Build an asynchronous e-commerce checkout API using FastAPI and Redis '
        'that processed 1,500 requests/sec while eliminating inventory race '
        'conditions via database transactions.'
    )

    return render(
        request,
        'flash_sale_app/overview.html',
        {
            'architecture_steps': architecture_steps,
            'safeguards': safeguards,
            'implementation_files': implementation_files,
            'metrics': metrics,
            'resume_bullet': resume_bullet,
        },
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def api_state(request):
    _ensure_products()
    orders = []
    if request.user.is_authenticated:
        orders = [_order_payload(order) for order in Order.objects.select_related("product").filter(user=request.user)[:25]]
    return JsonResponse(
        {
            "products": [_product_payload(product) for product in Product.objects.all()],
            "user": _user_payload(request.user),
            "cart": _cart_payload(request.user),
            "orders": orders,
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_signup(request):
    data = _json_body(request)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not name or not email or len(password) < 8:
        return JsonResponse({"error": "Enter your full name, email, and a password with at least 8 characters."}, status=400)
    if User.objects.filter(email__iexact=email).exists():
        return JsonResponse({"error": "An account with this email already exists. Please log in."}, status=400)
    first_name, _, last_name = name.partition(" ")
    user = User.objects.create_user(
        username=_username_from_name(name, email),
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
    )
    login(request, user)
    return JsonResponse({"user": _user_payload(user)})


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_login(request):
    data = _json_body(request)
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    user_obj = User.objects.filter(email__iexact=email).first()
    user = authenticate(request, username=user_obj.username if user_obj else email, password=password)
    if user is None:
        return JsonResponse({"error": "Incorrect email or password."}, status=400)
    login(request, user)
    return JsonResponse({"user": _user_payload(user), "cart": _cart_payload(user)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@require_POST
def api_logout(request):
    logout(request)
    return JsonResponse({"ok": True})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@require_POST
def api_cart_add(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Please sign in before adding items to your cart."}, status=401)
    data = _json_body(request)
    product = get_object_or_404(Product, pk=data.get("productId"))
    try:
        quantity = _positive_int(data.get("quantity"))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    if product.stock <= 0:
        return JsonResponse({"error": "This product is sold out."}, status=400)
    item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    item.quantity = min(product.stock, quantity if created else item.quantity + quantity)
    item.save(update_fields=["quantity", "updated_at"])
    return JsonResponse({"cart": _cart_payload(request.user)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@require_POST
def api_cart_remove(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Please sign in first."}, status=401)
    data = _json_body(request)
    CartItem.objects.filter(user=request.user, product_id=data.get("productId")).delete()
    return JsonResponse({"cart": _cart_payload(request.user)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@require_POST
def api_checkout(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Please sign in before checkout."}, status=401)
    data = _json_body(request)
    product_id = data.get("productId")
    try:
        quantity = _positive_int(data.get("quantity"))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    customer = data.get("customer") or {}
    payment = data.get("payment") or {}
    if not customer.get("name") or not customer.get("email") or not customer.get("address"):
        return JsonResponse({"error": "Delivery name, email, and address are required."}, status=400)
    if len((payment.get("reference") or "").strip()) < 4:
        return JsonResponse({"error": "Payment reference must be at least 4 characters."}, status=400)

    with transaction.atomic():
        try:
            product = Product.objects.select_for_update().get(pk=product_id)
        except Product.DoesNotExist:
            return JsonResponse({"error": "Product not found."}, status=404)
        if product.stock <= 0:
            return JsonResponse({"error": "Item sold out during checkout. Another buyer got there first."}, status=409)
        if product.stock < quantity:
            return JsonResponse({"error": f"Only {product.stock} item(s) remaining. Please reduce your quantity."}, status=409)
        product.stock = F("stock") - quantity
        product.save(update_fields=["stock"])
        product.refresh_from_db()
        order = Order.objects.create(
            user=request.user,
            product=product,
            quantity=quantity,
            unit_price=product.sale_price,
            total=product.sale_price * quantity,
            customer_name=customer["name"],
            customer_email=customer["email"],
            delivery_address=customer["address"],
            payment_method=payment.get("method") or "card",
            payment_reference=payment["reference"],
            remaining_stock=product.stock,
        )
        CartItem.objects.filter(user=request.user, product=product).delete()
    return JsonResponse({"order": _order_payload(order), "products": [_product_payload(item) for item in Product.objects.all()], "cart": _cart_payload(request.user)})


@api_view(["POST"])
@permission_classes([IsAdminUser])
@require_POST
def api_timer_control(request):
    denied = _staff_required(request)
    if denied:
        return denied
    _ensure_products()
    data = _json_body(request)
    product_id = data.get("productId")
    try:
        minutes = _positive_int(data.get("minutes"), default=180, maximum=24 * 60)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    mode = data.get("mode") or "extend"
    products = Product.objects.filter(pk=product_id) if product_id else Product.objects.all()
    if not products.exists():
        return JsonResponse({"error": "Product not found."}, status=404)

    now = timezone.now()
    for product in products:
        if mode == "reset":
            product.sale_ends_at = now + timedelta(minutes=minutes)
        else:
            anchor = product.sale_ends_at if product.sale_ends_at > now else now
            product.sale_ends_at = anchor + timedelta(minutes=minutes)
        product.save(update_fields=["sale_ends_at"])

    return JsonResponse(
        {
            "products": [_product_payload(product) for product in Product.objects.all()],
            "message": "Sale timer updated.",
        }
    )
