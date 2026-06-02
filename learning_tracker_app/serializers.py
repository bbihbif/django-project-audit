from rest_framework import serializers

from .models import LearningProfile, LearningSession, Resource, WeeklyGoal


class LearningProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningProfile
        fields = ["id", "user", "bio", "xp", "rank", "created_at"]
        read_only_fields = ["xp", "rank", "created_at"]


class LearningSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningSession
        fields = ["id", "user", "title", "topic", "duration_minutes", "difficulty", "notes", "resource_link", "completed_at"]
        read_only_fields = ["user", "completed_at"]

    def validate_duration_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("Duration must be greater than zero.")
        return value


class WeeklyGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeeklyGoal
        fields = ["id", "user", "goal_title", "target_hours", "deadline", "completed", "created_at"]
        read_only_fields = ["user", "created_at"]


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ["id", "user", "title", "url", "category", "saved_at"]
        read_only_fields = ["user", "saved_at"]


class CreateLearningSessionSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160)
    topic = serializers.CharField(max_length=80)
    durationMinutes = serializers.IntegerField(min_value=1)
    difficulty = serializers.ChoiceField(choices=LearningSession.Difficulty.values, required=False)
    notes = serializers.CharField(required=False, allow_blank=True)
    resourceLink = serializers.URLField(required=False, allow_blank=True)
