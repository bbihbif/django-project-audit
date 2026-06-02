from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api import (
    ApiKeyViewSet,
    DeliveryLogViewSet,
    NotificationEventViewSet,
    NotificationStateAPIView,
    NotificationTemplateViewSet,
    ReplayEventAPIView,
    RetryEventAPIView,
    SendNotificationAPIView,
    TenantViewSet,
    WebhookEndpointViewSet,
    WorkerTickAPIView,
)
from . import views


app_name = "notification_engine_app"

router = DefaultRouter()
router.register("tenants", TenantViewSet, basename="api-tenant")
router.register("templates", NotificationTemplateViewSet, basename="api-template")
router.register("events", NotificationEventViewSet, basename="api-event")
router.register("delivery-logs", DeliveryLogViewSet, basename="api-delivery-log")
router.register("webhooks", WebhookEndpointViewSet, basename="api-webhook")
router.register("api-keys", ApiKeyViewSet, basename="api-key")

urlpatterns = [
    path("", views.overview, name="overview"),
    path("api/v1/", include(router.urls)),
    path("api/v1/state/", NotificationStateAPIView.as_view(), name="drf_state"),
    path("api/v1/notifications/send/", SendNotificationAPIView.as_view(), name="drf_send"),
    path("api/v1/workers/tick/", WorkerTickAPIView.as_view(), name="drf_worker_tick"),
    path("api/v1/events/<int:event_id>/retry/", RetryEventAPIView.as_view(), name="drf_retry"),
    path("api/v1/events/<int:event_id>/replay/", ReplayEventAPIView.as_view(), name="drf_replay"),
    path("api/state/", views.api_state, name="api_state"),
    path("api/notifications/send/", views.api_send, name="api_send"),
    path("api/workers/tick/", views.api_worker_tick, name="api_worker_tick"),
    path("api/events/<int:event_id>/retry/", views.api_retry, name="api_retry"),
    path("api/events/<int:event_id>/replay/", views.api_replay, name="api_replay"),
]
