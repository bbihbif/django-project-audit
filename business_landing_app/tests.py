from django.test import TestCase
from django.urls import reverse


class BusinessLandingTests(TestCase):
    def test_g1_landing_page_loads_booking_ui(self):
        response = self.client.get(reverse("business_landing_app:overview"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "G1 Driving School")
        self.assertContains(response, "Pick Your Learning Path")
        self.assertContains(response, "Submit Booking Request")
        self.assertContains(response, "wa.me/2347069987257")

    def test_booking_api_validates_request_and_returns_whatsapp_url(self):
        response = self.client.post(
            "/business-landing/api/v1/bookings/",
            {
                "first_name": "Ada",
                "last_name": "Driver",
                "phone": "08000000000",
                "package": "Beginners",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 202)
        self.assertIn("wa.me/2347069987257", response.json()["whatsappUrl"])
