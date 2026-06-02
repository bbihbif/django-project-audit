from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .drf_api import CartAddAPIView, CartItemViewSet, CheckoutAPIView, FlashSaleStateAPIView, OrderViewSet, ProductViewSet, SignupAPIView, TimerControlAPIView
from . import views


app_name = 'flash_sale_app'

router = DefaultRouter()
router.register("products", ProductViewSet, basename="api-product")
router.register("cart-items", CartItemViewSet, basename="api-cart-item")
router.register("orders", OrderViewSet, basename="api-order")

urlpatterns = [
    path('', views.overview, name='overview'),
    path('api/v1/', include(router.urls)),
    path('api/v1/state/', FlashSaleStateAPIView.as_view(), name='drf_state'),
    path('api/v1/signup/', SignupAPIView.as_view(), name='drf_signup'),
    path('api/v1/cart/add/', CartAddAPIView.as_view(), name='drf_cart_add'),
    path('api/v1/checkout/', CheckoutAPIView.as_view(), name='drf_checkout'),
    path('api/v1/timers/', TimerControlAPIView.as_view(), name='drf_timer_control'),
    path('api/state/', views.api_state, name='api_state'),
    path('api/signup/', views.api_signup, name='api_signup'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/logout/', views.api_logout, name='api_logout'),
    path('api/cart/add/', views.api_cart_add, name='api_cart_add'),
    path('api/cart/remove/', views.api_cart_remove, name='api_cart_remove'),
    path('api/checkout/', views.api_checkout, name='api_checkout'),
    path('api/timers/', views.api_timer_control, name='api_timer_control'),
]
