from rest_framework import serializers

from .models import ApiKey, DeliveryLog, NotificationEvent, NotificationTemplate, Tenant, WebhookEndpoint


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = "__all__"


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = "__all__"


class NotificationEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationEvent
        fields = "__all__"
        read_only_fields = ["correlation_id", "request_signature", "rendered_body", "topic", "partition", "offset", "sent_at"]


class DeliveryLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryLog
        fields = "__all__"
        read_only_fields = fields


class WebhookEndpointSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookEndpoint
        fields = ["id", "tenant", "name", "url", "is_active", "created_at"]
        read_only_fields = ["created_at"]


class ApiKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiKey
        fields = ["id", "tenant", "label", "scopes", "is_active", "created_at", "last_used_at"]
        read_only_fields = fields


class SendNotificationSerializer(serializers.Serializer):
    eventType = serializers.CharField(max_length=120, required=False)
    event_type = serializers.CharField(max_length=120, required=False)
    channel = serializers.ChoiceField(choices=["email", "sms", "push", "auto"], default="email")
    recipient = serializers.CharField(max_length=255)
    priority = serializers.IntegerField(min_value=1, max_value=10, required=False)
    templateId = serializers.IntegerField(required=False)
    template_id = serializers.IntegerField(required=False)
    idempotencyKey = serializers.CharField(max_length=120, required=False, allow_blank=True)
    payload = serializers.JSONField(required=False)

    def validate(self, attrs):
        if not attrs.get("recipient", "").strip():
            raise serializers.ValidationError("A recipient is required.")
        return attrs
