import json

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import NotificationEvent


class NotificationEngineTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)
        self.user = User.objects.create_user(username="notificationadmin", password="strongpass123", is_staff=True)
        self.client.force_login(self.user)

    def post_json(self, path, payload):
        return self.client.post(path, data=json.dumps(payload), content_type="application/json")

    def test_overview_loads_control_center_assets(self):
        response = self.client.get(reverse("notification_engine_app:overview"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enterprise Event-Driven Notification Engine")
        self.assertContains(response, "css/notification_engine.css")
        self.assertContains(response, "js/notification_engine.js")

    def test_send_api_publishes_event_with_topic_and_correlation_id(self):
        response = self.post_json(
            "/notification-engine/api/notifications/send/",
            {
                "eventType": "order_shipped",
                "channel": "auto",
                "recipient": "buyer@example.com",
                "priority": 9,
                "payload": {
                    "first_name": "Ada",
                    "order_id": "AT-1001",
                    "tracking_id": "TRX-1001",
                    "country": "US",
                },
            },
        )

        self.assertEqual(response.status_code, 202)
        event = NotificationEvent.objects.get(pk=response.json()["eventId"])
        self.assertEqual(event.channel, NotificationEvent.Channel.EMAIL)
        self.assertIn("notifications.email", event.topic)
        self.assertTrue(event.correlation_id.startswith("corr_"))
        self.assertIn("Ada", event.rendered_body)

    def test_worker_tick_moves_queued_events_to_sent_or_retry(self):
        send_response = self.post_json(
            "/notification-engine/api/notifications/send/",
            {
                "eventType": "drop_alert",
                "channel": "push",
                "recipient": "device:android:123",
                "payload": {"first_name": "Stephen", "product": "GPU", "window_end": "18:00 UTC"},
            },
        )
        event_id = send_response.json()["eventId"]

        tick_response = self.post_json("/notification-engine/api/workers/tick/", {"limit": 10})

        self.assertEqual(tick_response.status_code, 200)
        NotificationEvent.objects.get(pk=event_id).refresh_from_db()
        self.assertEqual(NotificationEvent.objects.get(pk=event_id).status, NotificationEvent.Status.SENT)

    def test_dead_letter_event_can_be_replayed(self):
        self.client.get("/notification-engine/api/state/")
        dead_letter = NotificationEvent.objects.filter(status=NotificationEvent.Status.DEAD_LETTER).first()

        response = self.post_json(f"/notification-engine/api/events/{dead_letter.id}/replay/", {})

        self.assertEqual(response.status_code, 201)
        replay = NotificationEvent.objects.get(pk=response.json()["eventId"])
        self.assertEqual(replay.status, NotificationEvent.Status.QUEUED)
        self.assertTrue(replay.event_type.endswith(".replay"))

    def test_drf_send_endpoint_publishes_notification(self):
        response = self.post_json(
            "/notification-engine/api/v1/notifications/send/",
            {
                "eventType": "login_otp",
                "channel": "sms",
                "recipient": "+2347000000002",
                "payload": {"otp": "123456", "ttl_minutes": 10},
            },
        )

        self.assertEqual(response.status_code, 202)
        self.assertTrue(NotificationEvent.objects.filter(pk=response.json()["eventId"]).exists())
