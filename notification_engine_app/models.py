from django.db import models
from django.utils import timezone


class Tenant(models.Model):
    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    kafka_topic_prefix = models.CharField(max_length=80, default="tenant.default")
    rate_limit_per_minute = models.PositiveIntegerField(default=1200)
    isolated_topics = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class NotificationTemplate(models.Model):
    class Channel(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"
        PUSH = "push", "Push"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="templates")
    name = models.CharField(max_length=120)
    channel = models.CharField(max_length=20, choices=Channel.choices)
    subject = models.CharField(max_length=180, blank=True)
    body = models.TextField()
    version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["channel", "name", "-version"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "name", "channel", "version"],
                name="unique_notification_template_version",
            )
        ]

    def __str__(self):
        return f"{self.name} v{self.version}"


class NotificationEvent(models.Model):
    class Channel(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"
        PUSH = "push", "Push"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"
        RETRYING = "retrying", "Retrying"
        DEAD_LETTER = "dead_letter", "Dead letter"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="events")
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="events",
    )
    event_type = models.CharField(max_length=120)
    channel = models.CharField(max_length=20, choices=Channel.choices)
    recipient = models.CharField(max_length=255)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.QUEUED)
    priority = models.PositiveSmallIntegerField(default=5)
    payload = models.JSONField(default=dict, blank=True)
    rendered_body = models.TextField(blank=True)
    topic = models.CharField(max_length=120, db_index=True)
    partition = models.PositiveSmallIntegerField(default=0)
    offset = models.PositiveIntegerField(default=0)
    correlation_id = models.CharField(max_length=64, unique=True)
    idempotency_key = models.CharField(max_length=120, blank=True, db_index=True)
    request_signature = models.CharField(max_length=128, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    max_attempts = models.PositiveSmallIntegerField(default=4)
    last_error = models.TextField(blank=True)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "channel", "created_at"]),
            models.Index(fields=["topic", "partition", "offset"]),
        ]

    def __str__(self):
        return f"{self.event_type} -> {self.recipient}"


class DeliveryLog(models.Model):
    event = models.ForeignKey(NotificationEvent, on_delete=models.CASCADE, related_name="delivery_logs")
    provider = models.CharField(max_length=80)
    status = models.CharField(max_length=40)
    response = models.JSONField(default=dict, blank=True)
    latency_ms = models.PositiveIntegerField(default=0)
    correlation_id = models.CharField(max_length=64, db_index=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.provider}: {self.status}"


class WebhookEndpoint(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="webhooks")
    name = models.CharField(max_length=120)
    url = models.URLField()
    signing_secret_hash = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ApiKey(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="api_keys")
    label = models.CharField(max_length=100)
    key_hash = models.CharField(max_length=128)
    scopes = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.label
