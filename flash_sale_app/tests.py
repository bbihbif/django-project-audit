import json

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.utils import timezone

from .models import CartItem, Product
from .views import _ensure_products


class FlashSaleApiTests(TestCase):
    def setUp(self):
        _ensure_products()
        self.client = Client(enforce_csrf_checks=False)

    def post_json(self, path, payload):
        return self.client.post(path, data=json.dumps(payload), content_type="application/json")

    def test_signup_uses_name_for_display_and_session_survives_state_reload(self):
        response = self.post_json(
            "/flash-sale/api/signup/",
            {"name": "Ada Buyer", "email": "ada@example.com", "password": "strongpass123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"], {"name": "Ada Buyer", "email": "ada@example.com"})
        self.assertNotEqual(User.objects.get(email="ada@example.com").username, "ada@example.com")
        self.assertEqual(self.client.get("/flash-sale/api/state/").json()["user"]["name"], "Ada Buyer")

    def test_login_restores_user_from_server_session(self):
        user = User.objects.create_user(
            username="samclient",
            email="sam@example.com",
            password="strongpass123",
            first_name="Sam",
            last_name="Client",
        )

        response = self.post_json(
            "/flash-sale/api/login/",
            {"email": user.email, "password": "strongpass123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["name"], "Sam Client")
        self.assertEqual(self.client.get("/flash-sale/api/state/").json()["user"]["email"], user.email)

    def test_cart_quantity_is_persisted_for_logged_in_user(self):
        self.post_json(
            "/flash-sale/api/signup/",
            {"name": "Cart Buyer", "email": "cart@example.com", "password": "strongpass123"},
        )
        product = Product.objects.first()

        response = self.post_json("/flash-sale/api/cart/add/", {"productId": product.id, "quantity": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["cart"][0]["quantity"], 2)
        self.assertEqual(CartItem.objects.get(product=product).quantity, 2)

    def test_admin_can_extend_global_sale_timer(self):
        admin = User.objects.create_user(username="timeradmin", password="strongpass123", is_staff=True)
        self.client.force_login(admin)
        product = Product.objects.first()
        before = product.sale_ends_at

        response = self.post_json("/flash-sale/api/timers/", {"mode": "extend", "minutes": 20})

        self.assertEqual(response.status_code, 200)
        product.refresh_from_db()
        self.assertGreater(product.sale_ends_at, before)

    def test_admin_can_reset_single_product_timer(self):
        admin = User.objects.create_user(username="timeradmin2", password="strongpass123", is_staff=True)
        self.client.force_login(admin)
        product = Product.objects.first()

        response = self.post_json("/flash-sale/api/timers/", {"mode": "reset", "productId": product.id, "minutes": 180})

        self.assertEqual(response.status_code, 200)
        product.refresh_from_db()
        self.assertGreater(product.sale_ends_at, timezone.now())

    def test_drf_authenticated_cart_add_endpoint_uses_jwt(self):
        user = User.objects.create_user(username="apiuser", password="strongpass123")
        token_response = self.post_json("/api/auth/token/", {"username": user.username, "password": "strongpass123"})
        product = Product.objects.first()

        response = self.client.post(
            "/flash-sale/api/v1/cart/add/",
            data=json.dumps({"productId": product.id, "quantity": 1}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token_response.json()['access']}",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(CartItem.objects.get(user=user, product=product).quantity, 1)
from django.urls import reverse


class FlashSaleOverviewTests(TestCase):
    def test_overview_loads_case_study_content(self):
        response = self.client.get(reverse('flash_sale_app:overview'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'High-Performance Flash-Sale & Inventory System')
        self.assertContains(response, 'FastAPI')
        self.assertContains(response, 'Redis Lua')
        self.assertContains(response, '1,500 requests/sec')
        self.assertContains(response, 'css/flashdrop.css')
        self.assertContains(response, 'js/flashdrop.js')
