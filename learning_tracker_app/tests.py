import json
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import LearningSession, WeeklyGoal


class LearningTrackerTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)
        self.user = User.objects.create_user(username="learner", password="strongpass123")
        self.client.force_login(self.user)

    def post_json(self, path, payload):
        return self.client.post(path, data=json.dumps(payload), content_type="application/json")

    def test_learning_tracker_page_loads_assets(self):
        response = self.client.get(reverse("learning_tracker_app:overview"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Learning Tracker")
        self.assertContains(response, "css/learning_tracker.css")
        self.assertContains(response, "js/learning_tracker.js")

    def test_session_api_creates_learning_session(self):
        response = self.post_json(
            "/learning-tracker/api/sessions/",
            {"title": "Django Forms", "topic": "Django", "durationMinutes": 45, "difficulty": "medium"},
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(LearningSession.objects.filter(title="Django Forms").exists())
        self.assertIn("snapshot", response.json())

    def test_goal_toggle_updates_goal_state(self):
        goal = WeeklyGoal.objects.create(
            user=self.user,
            goal_title="Finish ownership hardening",
            target_hours=4,
            deadline=timezone.localdate() + timedelta(days=7),
        )
        original = goal.completed

        response = self.post_json(f"/learning-tracker/api/goals/{goal.id}/toggle/", {})

        self.assertEqual(response.status_code, 200)
        goal.refresh_from_db()
        self.assertNotEqual(goal.completed, original)

    def test_drf_session_create_endpoint_uses_serializer_validation(self):
        response = self.post_json(
            "/learning-tracker/api/v1/sessions/create/",
            {"title": "DRF Serializers", "topic": "Django", "durationMinutes": 35},
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(LearningSession.objects.filter(title="DRF Serializers").exists())
