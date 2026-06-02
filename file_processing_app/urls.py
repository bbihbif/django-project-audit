from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api import (
    AccessLogViewSet,
    CreateShareLinkAPIView,
    FileAssetViewSet,
    FileProcessingStateAPIView,
    ProcessQueueAPIView,
    ProcessingJobViewSet,
    ShareLinkViewSet,
    StorageBucketViewSet,
    UploadChunkAPIView,
    UploadChunkViewSet,
    UploadSessionAPIView,
)
from . import views


app_name = "file_processing_app"

router = DefaultRouter()
router.register("buckets", StorageBucketViewSet, basename="api-bucket")
router.register("files", FileAssetViewSet, basename="api-file")
router.register("jobs", ProcessingJobViewSet, basename="api-job")
router.register("chunks", UploadChunkViewSet, basename="api-chunk")
router.register("shares", ShareLinkViewSet, basename="api-share")
router.register("access-logs", AccessLogViewSet, basename="api-access-log")

urlpatterns = [
    path("", views.overview, name="overview"),
    path("api/v1/", include(router.urls)),
    path("api/v1/state/", FileProcessingStateAPIView.as_view(), name="drf_state"),
    path("api/v1/uploads/session/", UploadSessionAPIView.as_view(), name="drf_upload_session"),
    path("api/v1/uploads/<str:upload_id>/chunks/", UploadChunkAPIView.as_view(), name="drf_upload_chunk"),
    path("api/v1/process/", ProcessQueueAPIView.as_view(), name="drf_process_queue"),
    path("api/v1/files/<int:file_id>/share/", CreateShareLinkAPIView.as_view(), name="drf_share"),
    path("api/state/", views.api_state, name="api_state"),
    path("api/uploads/session/", views.api_upload_session, name="api_upload_session"),
    path("api/uploads/<str:upload_id>/chunks/", views.api_upload_chunk, name="api_upload_chunk"),
    path("api/process/", views.api_process_queue, name="api_process_queue"),
    path("api/files/<int:file_id>/share/", views.api_share, name="api_share"),
]
