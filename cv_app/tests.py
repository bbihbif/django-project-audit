from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class HomePageTests(TestCase):
    def test_homepage_loads_cv_content(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ohanugo Stephen')
        self.assertContains(response, 'Python and Django Developer')
        self.assertContains(response, 'G1 Driving School Landing Page')
        self.assertContains(response, '/business-landing/')
        self.assertContains(response, 'Learning Tracker')
        self.assertContains(response, '/learning-tracker/')
        self.assertContains(response, 'Personal CV Website')
        self.assertContains(response, 'High-Performance Flash-Sale')
        self.assertContains(response, 'Inventory System')
        self.assertContains(response, '/flash-sale/')
        self.assertContains(response, 'Enterprise Event-Driven Notification Engine')
        self.assertContains(response, '/notification-engine/')
        self.assertContains(response, 'Secure File Processing')
        self.assertContains(response, 'Metadata API')
        self.assertContains(response, '/file-processing/')

    def test_portfolio_api_exposes_project_data(self):
        response = self.client.get('/api/v1/portfolio/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['profile']['name'], 'Ohanugo Stephen')
        self.assertIn('projects', response.json())

    def test_jwt_token_endpoint_issues_access_and_refresh_tokens(self):
        User.objects.create_user(username='jwtuser', password='strongpass123')

        response = self.client.post(
            '/api/auth/token/',
            {'username': 'jwtuser', 'password': 'strongpass123'},
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.json())
        self.assertIn('refresh', response.json())
