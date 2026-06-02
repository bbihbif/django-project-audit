import json

from asgiref.sync import async_to_sync
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from .models import FileAsset
from .services import (
    create_share_link_async,
    create_upload_session_async,
    process_queue_async,
    receive_chunk_async,
    serialize_file,
    serialize_share_link,
    storage_snapshot,
)


def _demo_owner(request):
    return request.user if request.user.is_authenticated else None


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


@ensure_csrf_cookie
def overview(request):
    context = {
        "title": "Secure File Processing & Metadata API",
        "resume_bullet": (
            "Built a secure media upload pipeline with presigned upload sessions, "
            "chunk tracking, asynchronous metadata extraction, compression jobs, "
            "thumbnail generation, signed sharing links, and audit logging."
        ),
    }
    return render(request, "file_processing_app/overview.html", context)


@api_view(["GET"])
@permission_classes([AllowAny])
def api_state(request):
    return JsonResponse(storage_snapshot(_demo_owner(request)))


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_upload_session(request):
    try:
        payload = async_to_sync(create_upload_session_async)(_json_body(request), _demo_owner(request))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"upload": payload, "snapshot": storage_snapshot(_demo_owner(request))}, status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_upload_chunk(request, upload_id):
    try:
        file = async_to_sync(receive_chunk_async)(upload_id, _json_body(request), _demo_owner(request))
    except FileAsset.DoesNotExist:
        return JsonResponse({"error": "Upload session not found."}, status=404)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"file": serialize_file(file), "snapshot": storage_snapshot(_demo_owner(request))})


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_process_queue(request):
    data = _json_body(request)
    try:
        limit = max(1, int(data.get("limit") or 4))
    except (TypeError, ValueError):
        return JsonResponse({"error": "Limit must be a valid number."}, status=400)
    jobs = async_to_sync(process_queue_async)(limit)
    return JsonResponse({"processed": [job.id for job in jobs], "snapshot": storage_snapshot()})


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_share(request, file_id):
    try:
        link = async_to_sync(create_share_link_async)(file_id, _json_body(request), _demo_owner(request))
    except FileAsset.DoesNotExist:
        return JsonResponse({"error": "File not found."}, status=404)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"share": serialize_share_link(link), "snapshot": storage_snapshot(_demo_owner(request))}, status=201)
