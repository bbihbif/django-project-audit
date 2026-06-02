from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api import (
    CreateLearningSessionAPIView,
    LearningProfileViewSet,
    LearningSessionViewSet,
    LearningStateAPIView,
    ResourceViewSet,
    ToggleGoalAPIView,
    WeeklyGoalViewSet,
)
from . import views


app_name = "learning_tracker_app"

router = DefaultRouter()
router.register("profiles", LearningProfileViewSet, basename="api-profile")
router.register("sessions", LearningSessionViewSet, basename="api-session")
router.register("goals", WeeklyGoalViewSet, basename="api-goal")
router.register("resources", ResourceViewSet, basename="api-resource")

urlpatterns = [
    path("", views.overview, name="overview"),
    path("api/v1/state/", LearningStateAPIView.as_view(), name="drf_state"),
    path("api/v1/sessions/create/", CreateLearningSessionAPIView.as_view(), name="drf_create_session"),
    path("api/v1/goals/<int:goal_id>/toggle/", ToggleGoalAPIView.as_view(), name="drf_toggle_goal"),
    path("api/v1/", include(router.urls)),
    path("api/state/", views.api_state, name="api_state"),
    path("api/sessions/", views.api_sessions, name="api_sessions"),
    path("api/goals/<int:goal_id>/toggle/", views.api_toggle_goal, name="api_toggle_goal"),
]
