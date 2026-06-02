from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import LearningProfile, LearningSession, Resource, WeeklyGoal
from .serializers import CreateLearningSessionSerializer, LearningProfileSerializer, LearningSessionSerializer, ResourceSerializer, WeeklyGoalSerializer
from .services import create_session, dashboard_snapshot, ensure_demo_data, toggle_goal


class LearningStateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(dashboard_snapshot(request.user))


class LearningProfileViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = LearningProfileSerializer

    def get_queryset(self):
        ensure_demo_data()
        return LearningProfile.objects.select_related("user").filter(user=self.request.user)


class LearningSessionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = LearningSessionSerializer

    def get_queryset(self):
        ensure_demo_data()
        return LearningSession.objects.select_related("user").filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WeeklyGoalViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = WeeklyGoalSerializer

    def get_queryset(self):
        ensure_demo_data()
        return WeeklyGoal.objects.select_related("user").filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ResourceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ResourceSerializer

    def get_queryset(self):
        ensure_demo_data()
        return Resource.objects.select_related("user").filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CreateLearningSessionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateLearningSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        session = create_session(serializer.validated_data, request.user)
        return Response({"sessionId": session.id, "snapshot": dashboard_snapshot(request.user)}, status=status.HTTP_201_CREATED)


class ToggleGoalAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, goal_id):
        try:
            goal = toggle_goal(goal_id, request.user)
        except WeeklyGoal.DoesNotExist:
            return Response({"detail": "Goal not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"goalId": goal.id, "snapshot": dashboard_snapshot(request.user)})
