from django.conf import settings
from django.db import models
from django.utils import timezone


class StorageBucket(models.Model):
    provider = models.CharField(max_length=40, default="minio")
    bucket_name = models.CharField(max_length=120, unique=True)
    region = models.CharField(max_length=60, default="local")
    raw_prefix = models.CharField(max_length=80, default="raw/")
    compressed_prefix = models.CharField(max_length=80, default="compressed/")
    thumbnail_prefix = models.CharField(max_length=80, default="thumbnails/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["bucket_name"]

    def __str__(self):
        return self.bucket_name


class FileAsset(models.Model):
    class Status(models.TextChoices):
        UPLOADING = "uploading", "Uploading"
        UPLOADED = "uploaded", "Uploaded"
        PROCESSING = "processing", "Processing"
        COMPRESSED = "compressed", "Compressed"
        READY = "ready", "Ready"
        REJECTED = "rejected", "Rejected"
        FAILED = "failed", "Failed"

    bucket = models.ForeignKey(StorageBucket, on_delete=models.PROTECT, related_name="files")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="file_assets", null=True, blank=True)
    upload_id = models.CharField(max_length=64, unique=True)
    original_name = models.CharField(max_length=220)
    storage_key = models.CharField(max_length=300, unique=True)
    mime_type = models.CharField(max_length=120)
    size = models.PositiveBigIntegerField()
    checksum = models.CharField(max_length=128, blank=True)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.UPLOADING)
    chunk_size = models.PositiveIntegerField(default=5 * 1024 * 1024)
    chunk_count = models.PositiveIntegerField(default=1)
    completed_chunks = models.PositiveIntegerField(default=0)
    risk_score = models.PositiveSmallIntegerField(default=0)
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["mime_type"]),
        ]

    def __str__(self):
        return self.original_name


class FileMetadata(models.Model):
    file = models.OneToOneField(FileAsset, on_delete=models.CASCADE, related_name="metadata")
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    duration_seconds = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True)
    codec = models.CharField(max_length=80, blank=True)
    bitrate = models.PositiveIntegerField(null=True, blank=True)
    compression_ratio = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    exif = models.JSONField(default=dict, blank=True)
    extracted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["file__original_name"]

    def __str__(self):
        return f"Metadata for {self.file.original_name}"


class UploadChunk(models.Model):
    file = models.ForeignKey(FileAsset, on_delete=models.CASCADE, related_name="chunks")
    index = models.PositiveIntegerField()
    size = models.PositiveIntegerField()
    checksum = models.CharField(max_length=128, blank=True)
    received_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["file", "index"]
        constraints = [
            models.UniqueConstraint(fields=["file", "index"], name="unique_upload_chunk_index")
        ]

    def __str__(self):
        return f"{self.file.upload_id}:{self.index}"


class ProcessingJob(models.Model):
    class JobType(models.TextChoices):
        VIRUS_SCAN = "virus_scan", "Virus scan"
        METADATA = "metadata", "Metadata"
        COMPRESSION = "compression", "Compression"
        THUMBNAIL = "thumbnail", "Thumbnail"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"

    file = models.ForeignKey(FileAsset, on_delete=models.CASCADE, related_name="jobs")
    job_type = models.CharField(max_length=30, choices=JobType.choices)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.QUEUED)
    progress = models.PositiveSmallIntegerField(default=0)
    queue_position = models.PositiveIntegerField(default=1)
    worker_name = models.CharField(max_length=80, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    log = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["status", "queue_position", "created_at"]
        indexes = [
            models.Index(fields=["status", "job_type"]),
            models.Index(fields=["file", "job_type"]),
        ]

    def __str__(self):
        return f"{self.job_type} for {self.file.original_name}"


class ShareLink(models.Model):
    file = models.ForeignKey(FileAsset, on_delete=models.CASCADE, related_name="share_links")
    token = models.CharField(max_length=96, unique=True)
    expires_at = models.DateTimeField()
    password_hash = models.CharField(max_length=128, blank=True)
    max_downloads = models.PositiveIntegerField(default=10)
    downloads = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Share link for {self.file.original_name}"


class AccessLog(models.Model):
    file = models.ForeignKey(FileAsset, on_delete=models.CASCADE, related_name="access_logs")
    action = models.CharField(max_length=60)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=240, blank=True)
    allowed = models.BooleanField(default=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.action} on {self.file.original_name}"
