from django.conf import settings
from django.db import models
from django.utils import timezone


class LearningProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_profile")
    bio = models.TextField(blank=True)
    xp = models.PositiveIntegerField(default=0)
    rank = models.CharField(max_length=80, default="Python Apprentice")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class LearningSession(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_sessions")
    title = models.CharField(max_length=160)
    topic = models.CharField(max_length=80)
    duration_minutes = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    notes = models.TextField(blank=True)
    resource_link = models.URLField(blank=True)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-completed_at"]

    def __str__(self):
        return self.title


class WeeklyGoal(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_goals")
    goal_title = models.CharField(max_length=180)
    target_hours = models.PositiveIntegerField(default=5)
    deadline = models.DateField()
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["completed", "deadline"]

    def __str__(self):
        return self.goal_title


class Resource(models.Model):
    class Category(models.TextChoices):
        PYTHON = "python", "Python"
        DJANGO = "django", "Django"
        JAVASCRIPT = "javascript", "JavaScript"
        DATABASES = "databases", "Databases"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_resources")
    title = models.CharField(max_length=180)
    url = models.URLField()
    category = models.CharField(max_length=40, choices=Category.choices)
    saved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["category", "title"]

    def __str__(self):
        return self.title
