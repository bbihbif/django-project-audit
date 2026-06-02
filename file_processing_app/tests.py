import json

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import FileAsset, FileMetadata, ShareLink, StorageBucket


class FileProcessingTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=False)
        self.user = User.objects.create_user(username="fileuser", password="strongpass123", is_staff=True)
        self.client.force_login(self.user)

    def post_json(self, path, payload):
        return self.client.post(path, data=json.dumps(payload), content_type="application/json")

    def test_overview_loads_pipeline_assets(self):
        response = self.client.get(reverse("file_processing_app:overview"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Secure File Processing")
        self.assertContains(response, "Metadata API")
        self.assertContains(response, "css/file_processing.css")
        self.assertContains(response, "js/file_processing.js")

    def test_upload_session_rejects_extension_spoofing(self):
        response = self.post_json(
            "/file-processing/api/uploads/session/",
            {"name": "payload.exe", "mimeType": "image/png", "size": 1024},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("blocked", response.json()["error"].lower())

    def test_chunked_upload_enqueues_processing_and_extracts_metadata(self):
        session_response = self.post_json(
            "/file-processing/api/uploads/session/",
            {
                "name": "clip.mp4",
                "mimeType": "video/mp4",
                "size": 10 * 1024 * 1024,
                "chunkSize": 5 * 1024 * 1024,
            },
        )

        self.assertEqual(session_response.status_code, 201)
        upload = session_response.json()["upload"]

        for index in range(upload["chunkCount"]):
            chunk_response = self.post_json(
                f"/file-processing/api/uploads/{upload['uploadId']}/chunks/",
                {"index": index, "size": upload["chunkSize"]},
            )
            self.assertEqual(chunk_response.status_code, 200)

        file = FileAsset.objects.get(upload_id=upload["uploadId"])
        self.assertEqual(file.status, FileAsset.Status.UPLOADED)
        self.assertEqual(file.completed_chunks, upload["chunkCount"])

        process_response = self.post_json("/file-processing/api/process/", {"limit": 20})

        self.assertEqual(process_response.status_code, 200)
        file.refresh_from_db()
        self.assertEqual(file.status, FileAsset.Status.READY)
        self.assertTrue(FileMetadata.objects.filter(file=file).exists())

    def test_ready_file_can_create_signed_share_link(self):
        bucket = StorageBucket.objects.create(bucket_name="owned-test-bucket")
        ready_file = FileAsset.objects.create(
            bucket=bucket,
            owner=self.user,
            upload_id="upl_owned_ready",
            original_name="owned-ready.png",
            storage_key="raw/test/upl_owned_ready-owned-ready.png",
            mime_type="image/png",
            size=2048,
            status=FileAsset.Status.READY,
        )

        response = self.post_json(
            f"/file-processing/api/files/{ready_file.id}/share/",
            {"expiresMinutes": 30, "maxDownloads": 3, "password": "secret"},
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["share"]["url"].startswith("/file-processing/share/"))
        self.assertEqual(ShareLink.objects.get(token=response.json()["share"]["token"]).max_downloads, 3)

    def test_drf_upload_session_endpoint_uses_serializer_validation(self):
        response = self.post_json(
            "/file-processing/api/v1/uploads/session/",
            {"name": "photo.png", "mimeType": "image/png", "size": 2048},
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("upload", response.json())
        self.assertTrue(FileAsset.objects.filter(original_name="photo.png").exists())
