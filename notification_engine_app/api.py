from asgiref.sync import async_to_sync
from rest_framework import status, viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ApiKey, DeliveryLog, NotificationEvent, NotificationTemplate, Tenant, WebhookEndpoint
from .serializers import (
    ApiKeySerializer,
    DeliveryLogSerializer,
    NotificationEventSerializer,
    NotificationTemplateSerializer,
    SendNotificationSerializer,
    TenantSerializer,
    WebhookEndpointSerializer,
)
from .services import dashboard_snapshot, ensure_demo_data, process_delivery_batch_async, publish_notification_async, replay_event_async, retry_event_async


class NotificationStateAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response(dashboard_snapshot())


class TenantViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = TenantSerializer
    queryset = Tenant.objects.all()


class NotificationTemplateViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = NotificationTemplateSerializer
    queryset = NotificationTemplate.objects.select_related("tenant").all()


class NotificationEventViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = NotificationEventSerializer
    queryset = NotificationEvent.objects.select_related("tenant", "template").all()

    def list(self, request, *args, **kwargs):
        ensure_demo_data()
        return super().list(request, *args, **kwargs)


class DeliveryLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = DeliveryLogSerializer
    queryset = DeliveryLog.objects.select_related("event").all()


class WebhookEndpointViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = WebhookEndpointSerializer
    queryset = WebhookEndpoint.objects.select_related("tenant").all()


class ApiKeyViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ApiKeySerializer
    queryset = ApiKey.objects.select_related("tenant").all()


class SendNotificationAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SendNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = async_to_sync(publish_notification_async)(serializer.validated_data)
        return Response({"eventId": event.id, "snapshot": dashboard_snapshot()}, status=status.HTTP_202_ACCEPTED)


class WorkerTickAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            limit = max(1, int(request.data.get("limit") or 6))
        except (TypeError, ValueError):
            return Response({"detail": "Limit must be a valid number."}, status=status.HTTP_400_BAD_REQUEST)
        processed = async_to_sync(process_delivery_batch_async)(limit)
        return Response({"processed": [event.id for event in processed], "snapshot": dashboard_snapshot()})


class RetryEventAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, event_id):
        try:
            event = async_to_sync(retry_event_async)(event_id)
        except NotificationEvent.DoesNotExist:
            return Response({"detail": "Notification event not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"eventId": event.id, "snapshot": dashboard_snapshot()})


class ReplayEventAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, event_id):
        try:
            event = async_to_sync(replay_event_async)(event_id)
        except NotificationEvent.DoesNotExist:
            return Response({"detail": "Notification event not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"eventId": event.id, "snapshot": dashboard_snapshot()}, status=status.HTTP_201_CREATED)
