import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from .models import WeeklyGoal
from .services import create_session, dashboard_snapshot, toggle_goal


def _demo_user(request):
    return request.user if request.user.is_authenticated else None


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


@ensure_csrf_cookie
def overview(request):
    return render(request, "learning_tracker_app/overview.html", {"title": "Learning Tracker"})


@api_view(["GET"])
@permission_classes([AllowAny])
def api_state(request):
    return JsonResponse(dashboard_snapshot(_demo_user(request)))


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_sessions(request):
    try:
        session = create_session(_json_body(request), _demo_user(request))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"sessionId": session.id, "snapshot": dashboard_snapshot(_demo_user(request))}, status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
@require_POST
def api_toggle_goal(request, goal_id):
    try:
        goal = toggle_goal(goal_id, _demo_user(request))
    except WeeklyGoal.DoesNotExist:
        return JsonResponse({"error": "Goal not found."}, status=404)
    return JsonResponse({"goalId": goal.id, "snapshot": dashboard_snapshot(_demo_user(request))})
