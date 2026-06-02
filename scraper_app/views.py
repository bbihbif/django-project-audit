import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from .services import advance_jobs, create_job, dashboard_snapshot


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


@ensure_csrf_cookie
def overview(request):
    return render(request, "scraper_app/overview.html", {"title": "Distributed Web Scraper Command Center"})


@api_view(["GET"])
@permission_classes([AllowAny])
def api_state(request):
    return JsonResponse(dashboard_snapshot())


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_create_job(request):
    try:
        job = create_job(_json_body(request))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"jobId": job.id, "snapshot": dashboard_snapshot()}, status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_advance(request):
    advanced = advance_jobs()
    return JsonResponse({"advanced": [job.id for job in advanced], "snapshot": dashboard_snapshot()})
