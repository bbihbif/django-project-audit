from rest_framework import status, viewsets
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ScrapeJob, ScrapeResult, ScraperLog, ScraperWorker
from .serializers import ScrapeJobSerializer, ScrapeResultSerializer, ScraperLogSerializer, ScraperWorkerSerializer
from .services import advance_jobs, create_job, dashboard_snapshot, ensure_demo_data


class ScraperStateAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response(dashboard_snapshot())


class ScrapeJobViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ScrapeJobSerializer
    queryset = ScrapeJob.objects.all()

    def list(self, request, *args, **kwargs):
        ensure_demo_data()
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        data = {
            "targetUrl": serializer.validated_data["target_url"],
            "maxPages": serializer.validated_data.get("max_pages"),
            "crawlDepth": serializer.validated_data.get("crawl_depth"),
            "requestDelay": serializer.validated_data.get("request_delay"),
            "useProxies": serializer.validated_data.get("use_proxies"),
            "selectors": serializer.validated_data.get("selectors"),
        }
        serializer.instance = create_job(data)


class ScrapeResultViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ScrapeResultSerializer
    queryset = ScrapeResult.objects.select_related("job").all()

    def list(self, request, *args, **kwargs):
        ensure_demo_data()
        return super().list(request, *args, **kwargs)


class ScraperWorkerViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ScraperWorkerSerializer
    queryset = ScraperWorker.objects.select_related("current_job").all()

    def list(self, request, *args, **kwargs):
        ensure_demo_data()
        return super().list(request, *args, **kwargs)


class ScraperLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ScraperLogSerializer
    queryset = ScraperLog.objects.select_related("job").all()

    def list(self, request, *args, **kwargs):
        ensure_demo_data()
        return super().list(request, *args, **kwargs)


class AdvanceJobsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            limit = max(1, int(request.data.get("limit") or 3))
        except (TypeError, ValueError):
            return Response({"detail": "Limit must be a valid number."}, status=status.HTTP_400_BAD_REQUEST)
        advanced = advance_jobs(limit=limit)
        return Response({"advanced": [job.id for job in advanced], "snapshot": dashboard_snapshot()}, status=status.HTTP_200_OK)
