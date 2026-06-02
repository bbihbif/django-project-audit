from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api import AdvanceJobsAPIView, ScrapeJobViewSet, ScrapeResultViewSet, ScraperLogViewSet, ScraperStateAPIView, ScraperWorkerViewSet
from . import views


app_name = "scraper_app"

router = DefaultRouter()
router.register("jobs", ScrapeJobViewSet, basename="api-job")
router.register("results", ScrapeResultViewSet, basename="api-result")
router.register("workers", ScraperWorkerViewSet, basename="api-worker")
router.register("logs", ScraperLogViewSet, basename="api-log")

urlpatterns = [
    path("", views.overview, name="overview"),
    path("api/v1/state/", ScraperStateAPIView.as_view(), name="drf_state"),
    path("api/v1/jobs/advance/", AdvanceJobsAPIView.as_view(), name="drf_advance"),
    path("api/v1/", include(router.urls)),
    path("api/state/", views.api_state, name="api_state"),
    path("api/jobs/create/", views.api_create_job, name="api_create_job"),
    path("api/jobs/advance/", views.api_advance, name="api_advance"),
]
