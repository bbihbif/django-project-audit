from django.contrib import admin

from .models import LearningProfile, LearningSession, Resource, WeeklyGoal


@admin.register(LearningProfile)
class LearningProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "xp", "rank", "created_at")
    search_fields = ("user__username", "user__email", "rank")


@admin.register(LearningSession)
class LearningSessionAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "topic", "duration_minutes", "difficulty", "completed_at")
    list_filter = ("topic", "difficulty")
    search_fields = ("title", "topic", "notes")


@admin.register(WeeklyGoal)
class WeeklyGoalAdmin(admin.ModelAdmin):
    list_display = ("goal_title", "user", "target_hours", "deadline", "completed")
    list_filter = ("completed", "deadline")
    search_fields = ("goal_title",)


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "category", "saved_at")
    list_filter = ("category",)
    search_fields = ("title", "url")
