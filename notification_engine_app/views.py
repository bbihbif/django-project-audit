import json

from asgiref.sync import async_to_sync
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from .models import NotificationEvent
from .services import (
    dashboard_snapshot,
    process_delivery_batch_async,
    publish_notification_async,
    replay_event_async,
    retry_event_async,
)


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


@ensure_csrf_cookie
def overview(request):
    context = {
        "title": "Enterprise Event-Driven Notification Engine",
        "stack": [
            "Django",
            "Async service layer",
            "Kafka-style topics",
            "Retry queues",
            "Dead-letter inspection",
            "RBAC-ready models",
            "Structured audit logs",
        ],
        "resume_bullet": (
            "Built an event-driven notification platform with async message publishing, "
            "Kafka-style topic routing, retry backoff, dead-letter replay, multi-tenant "
            "data isolation, and real-time operations APIs."
        ),
    }
    return render(request, "notification_engine_app/overview.html", context)


@api_view(["GET"])
@permission_classes([AllowAny])
def api_state(request):
    return JsonResponse(dashboard_snapshot())


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_send(request):
    try:
        event = async_to_sync(publish_notification_async)(_json_body(request))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"eventId": event.id, "snapshot": dashboard_snapshot()}, status=202)


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_worker_tick(request):
    data = _json_body(request)
    try:
        limit = max(1, int(data.get("limit") or 6))
    except (TypeError, ValueError):
        return JsonResponse({"error": "Limit must be a valid number."}, status=400)
    processed = async_to_sync(process_delivery_batch_async)(limit)
    return JsonResponse({"processed": [event.id for event in processed], "snapshot": dashboard_snapshot()})


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_retry(request, event_id):
    try:
        event = async_to_sync(retry_event_async)(event_id)
    except NotificationEvent.DoesNotExist:
        return JsonResponse({"error": "Notification event not found."}, status=404)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"eventId": event.id, "snapshot": dashboard_snapshot()})


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_replay(request, event_id):
    try:
        event = async_to_sync(replay_event_async)(event_id)
    except NotificationEvent.DoesNotExist:
        return JsonResponse({"error": "Notification event not found."}, status=404)
    return JsonResponse({"eventId": event.id, "snapshot": dashboard_snapshot()}, status=201)
