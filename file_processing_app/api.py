from asgiref.sync import async_to_sync
from rest_framework import status, viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AccessLog, FileAsset, ProcessingJob, ShareLink, StorageBucket, UploadChunk
from .serializers import (
    AccessLogSerializer,
    FileAssetSerializer,
    ProcessingJobSerializer,
    ShareLinkCreateSerializer,
    ShareLinkSerializer,
    StorageBucketSerializer,
    UploadChunkInputSerializer,
    UploadChunkSerializer,
    UploadSessionSerializer,
)
from .services import create_share_link_async, create_upload_session_async, process_queue_async, receive_chunk_async, storage_snapshot


class FileProcessingStateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(storage_snapshot())


class StorageBucketViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = StorageBucketSerializer
    queryset = StorageBucket.objects.all()


class FileAssetViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = FileAssetSerializer

    def get_queryset(self):
        return FileAsset.objects.select_related("bucket", "metadata").filter(owner=self.request.user)

    def list(self, request, *args, **kwargs):
        storage_snapshot()
        return super().list(request, *args, **kwargs)


class ProcessingJobViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ProcessingJobSerializer

    def get_queryset(self):
        return ProcessingJob.objects.select_related("file").filter(file__owner=self.request.user)


class UploadChunkViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = UploadChunkSerializer

    def get_queryset(self):
        return UploadChunk.objects.select_related("file").filter(file__owner=self.request.user)


class ShareLinkViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ShareLinkSerializer

    def get_queryset(self):
        return ShareLink.objects.select_related("file").filter(file__owner=self.request.user)


class AccessLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = AccessLogSerializer

    def get_queryset(self):
        return AccessLog.objects.select_related("file").filter(file__owner=self.request.user)


class UploadSessionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = UploadSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = async_to_sync(create_upload_session_async)(serializer.validated_data, request.user)
        return Response({"upload": payload, "snapshot": storage_snapshot(request.user)}, status=status.HTTP_201_CREATED)


class UploadChunkAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, upload_id):
        serializer = UploadChunkInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            file = async_to_sync(receive_chunk_async)(upload_id, serializer.validated_data, request.user)
        except FileAsset.DoesNotExist:
            return Response({"detail": "Upload session not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"file": FileAssetSerializer(file).data, "snapshot": storage_snapshot(request.user)})


class ProcessQueueAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            limit = max(1, int(request.data.get("limit") or 4))
        except (TypeError, ValueError):
            return Response({"detail": "Limit must be a valid number."}, status=status.HTTP_400_BAD_REQUEST)
        jobs = async_to_sync(process_queue_async)(limit)
        return Response({"processed": [job.id for job in jobs], "snapshot": storage_snapshot()})


class CreateShareLinkAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, file_id):
        serializer = ShareLinkCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            link = async_to_sync(create_share_link_async)(file_id, serializer.validated_data, request.user)
        except FileAsset.DoesNotExist:
            return Response({"detail": "File not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"share": ShareLinkSerializer(link).data, "snapshot": storage_snapshot(request.user)}, status=status.HTTP_201_CREATED)
