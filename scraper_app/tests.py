import json

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import ScrapeJob


class ScraperConsoleTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)
        self.user = User.objects.create_user(username="scraperadmin", password="strongpass123", is_staff=True)
        self.client.force_login(self.user)

    def post_json(self, path, payload):
        return self.client.post(path, data=json.dumps(payload), content_type="application/json")

    def test_scraper_route_is_django_served(self):
        response = self.client.get(reverse("scraper_app:overview"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Distributed Web Scraper Command Center")
        self.assertContains(response, "css/scraper_console.css")
        self.assertContains(response, "js/scraper_console.js")

    def test_create_job_api_persists_backend_job(self):
        response = self.post_json(
            "/scraper/api/jobs/create/",
            {"targetUrl": "https://example.com/catalog", "maxPages": 80, "crawlDepth": 2, "selectors": ["title", "price"]},
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(ScrapeJob.objects.filter(target_url="https://example.com/catalog").exists())
        self.assertIn("snapshot", response.json())

    def test_advance_jobs_updates_progress(self):
        create = self.post_json("/scraper/api/jobs/create/", {"targetUrl": "https://example.com"})
        job_id = create.json()["jobId"]

        response = self.post_json("/scraper/api/jobs/advance/", {})

        self.assertEqual(response.status_code, 200)
        job = ScrapeJob.objects.get(pk=job_id)
        self.assertEqual(job.status, ScrapeJob.Status.RUNNING)
        self.assertGreater(job.progress, 0)

    def test_drf_job_endpoint_creates_job_with_serializer_validation(self):
        response = self.post_json(
            "/scraper/api/v1/jobs/",
            {"target_url": "https://example.com/catalog", "max_pages": 50, "crawl_depth": 2},
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(ScrapeJob.objects.filter(target_url="https://example.com/catalog").exists())
