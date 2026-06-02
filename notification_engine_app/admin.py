from django.contrib import admin

from .models import ApiKey, DeliveryLog, NotificationEvent, NotificationTemplate, Tenant, WebhookEndpoint


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "kafka_topic_prefix", "rate_limit_per_minute", "isolated_topics")
    search_fields = ("name", "slug", "kafka_topic_prefix")


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "tenant", "channel", "version", "is_active", "updated_at")
    list_filter = ("channel", "is_active", "tenant")
    search_fields = ("name", "body", "subject")


@admin.register(NotificationEvent)
class NotificationEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "tenant", "channel", "recipient", "status", "attempts", "topic", "created_at")
    list_filter = ("status", "channel", "tenant", "topic")
    search_fields = ("recipient", "event_type", "correlation_id", "idempotency_key")
    readonly_fields = ("correlation_id", "request_signature", "created_at", "sent_at")


@admin.register(DeliveryLog)
class DeliveryLogAdmin(admin.ModelAdmin):
    list_display = ("event", "provider", "status", "latency_ms", "timestamp")
    list_filter = ("provider", "status")
    search_fields = ("event__recipient", "correlation_id")


@admin.register(WebhookEndpoint)
class WebhookEndpointAdmin(admin.ModelAdmin):
    list_display = ("name", "tenant", "url", "is_active", "created_at")
    list_filter = ("tenant", "is_active")
    search_fields = ("name", "url")


@admin.register(ApiKey)
class ApiKeyAdmin(admin.ModelAdmin):
    list_display = ("label", "tenant", "is_active", "created_at", "last_used_at")
    list_filter = ("tenant", "is_active")
    search_fields = ("label", "key_hash")
