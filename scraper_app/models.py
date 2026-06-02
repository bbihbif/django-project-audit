from django.db import models
from django.utils import timezone


class ScrapeJob(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        PAUSED = "paused", "Paused"

    target_url = models.URLField()
    max_pages = models.PositiveIntegerField(default=500)
    crawl_depth = models.PositiveSmallIntegerField(default=2)
    request_delay = models.DecimalField(max_digits=4, decimal_places=2, default=1)
    use_proxies = models.BooleanField(default=True)
    selectors = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    progress = models.PositiveSmallIntegerField(default=0)
    pages_scraped = models.PositiveIntegerField(default=0)
    failed_pages = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.target_url


class ScrapeResult(models.Model):
    job = models.ForeignKey(ScrapeJob, on_delete=models.CASCADE, related_name="results")
    title = models.CharField(max_length=220)
    url = models.URLField()
    price = models.CharField(max_length=80, blank=True)
    extracted = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class ScraperWorker(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        IDLE = "idle", "Idle"
        PAUSED = "paused", "Paused"
        DEGRADED = "degraded", "Degraded"

    name = models.CharField(max_length=80, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IDLE)
    current_job = models.ForeignKey(ScrapeJob, null=True, blank=True, on_delete=models.SET_NULL, related_name="workers")
    pages_per_minute = models.PositiveIntegerField(default=120)
    last_heartbeat = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ScraperLog(models.Model):
    class Level(models.TextChoices):
        INFO = "info", "Info"
        WARNING = "warning", "Warning"
        ERROR = "error", "Error"

    job = models.ForeignKey(ScrapeJob, null=True, blank=True, on_delete=models.CASCADE, related_name="logs")
    worker = models.CharField(max_length=80, blank=True)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.INFO)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.message
