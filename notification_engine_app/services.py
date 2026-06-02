import asyncio
import hashlib
import hmac
import json
import re
import secrets
from datetime import timedelta

from asgiref.sync import sync_to_async
from django.db import transaction
from django.db.models import Avg, Count, Q
from django.utils import timezone

from .models import ApiKey, DeliveryLog, NotificationEvent, NotificationTemplate, Tenant, WebhookEndpoint


KAFKA_TOPICS = [
    "notifications.email",
    "notifications.sms",
    "notifications.push",
    "notifications.retry",
    "notifications.deadletter",
    "analytics.events",
]

PROVIDERS = {
    NotificationEvent.Channel.EMAIL: "sendgrid",
    NotificationEvent.Channel.SMS: "twilio",
    NotificationEvent.Channel.PUSH: "fcm-apns",
}

RETRY_BACKOFF = [5, 30, 120]
SECRET = b"demo-notification-engine-secret"


def _topic_for(tenant, channel):
    channel_topic = {
        NotificationEvent.Channel.EMAIL: "notifications.email",
        NotificationEvent.Channel.SMS: "notifications.sms",
        NotificationEvent.Channel.PUSH: "notifications.push",
    }[channel]
    return f"{tenant.kafka_topic_prefix}.{channel_topic}"


def _topic_name(topic):
    return topic.split(".", 2)[-1] if topic.startswith("tenant.") else topic


def _next_offset(topic):
    return NotificationEvent.objects.filter(topic=topic).count() + 1042


def _correlation_id():
    return f"corr_{secrets.token_hex(12)}"


def _hash_secret(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _request_signature(payload):
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(SECRET, canonical, hashlib.sha256).hexdigest()


def render_template_body(body, payload):
    def replace(match):
        key = match.group(1).strip()
        return str(payload.get(key, match.group(0)))

    return re.sub(r"\{\{\s*([\w.]+)\s*\}\}", replace, body)


def ensure_demo_data():
    tenant, _ = Tenant.objects.get_or_create(
        slug="atlas-commerce",
        defaults={
            "name": "Atlas Commerce",
            "kafka_topic_prefix": "tenant.atlas",
            "rate_limit_per_minute": 1800,
        },
    )

    templates = [
        {
            "name": "shipment_update",
            "channel": NotificationTemplate.Channel.EMAIL,
            "subject": "Order {{order_id}} shipped",
            "body": "Hello {{first_name}}, your order #{{order_id}} has shipped. Tracking ID: {{tracking_id}}.",
        },
        {
            "name": "otp_sms",
            "channel": NotificationTemplate.Channel.SMS,
            "body": "Your Atlas verification code is {{otp}}. It expires in {{ttl_minutes}} minutes.",
        },
        {
            "name": "flash_push",
            "channel": NotificationTemplate.Channel.PUSH,
            "subject": "Drop is live",
            "body": "{{first_name}}, the {{product}} drop is live. Priority window closes at {{window_end}}.",
        },
    ]
    for template in templates:
        NotificationTemplate.objects.get_or_create(
            tenant=tenant,
            name=template["name"],
            channel=template["channel"],
            version=1,
            defaults=template,
        )

    WebhookEndpoint.objects.get_or_create(
        tenant=tenant,
        name="Warehouse Fulfillment Webhook",
        defaults={
            "url": "https://example.internal/webhooks/notifications",
            "signing_secret_hash": _hash_secret("warehouse-secret"),
        },
    )
    ApiKey.objects.get_or_create(
        tenant=tenant,
        label="Operations Console",
        defaults={
            "key_hash": _hash_secret("demo-api-key"),
            "scopes": ["notifications:write", "events:read", "analytics:read"],
        },
    )

    if not NotificationEvent.objects.filter(tenant=tenant).exists():
        demo_events = [
            ("order_shipped", NotificationEvent.Channel.EMAIL, "customer@example.com", NotificationEvent.Status.SENT),
            ("order_shipped", NotificationEvent.Channel.EMAIL, "fail-sendgrid@example.com", NotificationEvent.Status.RETRYING),
            ("login_otp", NotificationEvent.Channel.SMS, "+2347000000001", NotificationEvent.Status.SENT),
            ("drop_alert", NotificationEvent.Channel.PUSH, "device:ios:9df", NotificationEvent.Status.QUEUED),
            ("billing_receipt", NotificationEvent.Channel.EMAIL, "finance@example.com", NotificationEvent.Status.DEAD_LETTER),
        ]
        for index, (event_type, channel, recipient, status) in enumerate(demo_events):
            template = NotificationTemplate.objects.filter(tenant=tenant, channel=channel, is_active=True).first()
            topic = _topic_for(tenant, channel)
            event = NotificationEvent.objects.create(
                tenant=tenant,
                template=template,
                event_type=event_type,
                channel=channel,
                recipient=recipient,
                status=status,
                priority=9 - index,
                payload={
                    "first_name": "Stephen",
                    "order_id": f"AT-{9270 + index}",
                    "tracking_id": f"TRX-{92822 + index}",
                    "otp": "184992",
                    "ttl_minutes": 10,
                    "product": "limited inventory",
                    "window_end": "18:00 UTC",
                },
                rendered_body=render_template_body(template.body if template else "", {
                    "first_name": "Stephen",
                    "order_id": f"AT-{9270 + index}",
                    "tracking_id": f"TRX-{92822 + index}",
                    "otp": "184992",
                    "ttl_minutes": 10,
                    "product": "limited inventory",
                    "window_end": "18:00 UTC",
                }),
                topic=topic,
                partition=index % 3,
                offset=_next_offset(topic),
                correlation_id=_correlation_id(),
                attempts=1 if status in {NotificationEvent.Status.RETRYING, NotificationEvent.Status.DEAD_LETTER} else 0,
                last_error="Provider timeout after 2.4s" if status != NotificationEvent.Status.SENT else "",
                next_retry_at=timezone.now() + timedelta(seconds=30) if status == NotificationEvent.Status.RETRYING else None,
                sent_at=timezone.now() if status == NotificationEvent.Status.SENT else None,
            )
            DeliveryLog.objects.create(
                event=event,
                provider=PROVIDERS[channel],
                status=status,
                latency_ms=80 + (index * 31),
                correlation_id=event.correlation_id,
                response={"topic": _topic_name(topic), "partition": event.partition, "offset": event.offset},
            )

    return tenant


def _event_payload(event):
    return {
        "id": event.id,
        "eventType": event.event_type,
        "channel": event.channel,
        "recipient": event.recipient,
        "status": event.status,
        "priority": event.priority,
        "topic": _topic_name(event.topic),
        "partition": event.partition,
        "offset": event.offset,
        "attempts": event.attempts,
        "correlationId": event.correlation_id,
        "renderedBody": event.rendered_body,
        "lastError": event.last_error,
        "createdAt": timezone.localtime(event.created_at).strftime("%Y-%m-%d %H:%M:%S"),
    }


def _template_payload(template):
    return {
        "id": template.id,
        "name": template.name,
        "channel": template.channel,
        "subject": template.subject,
        "body": template.body,
        "version": template.version,
    }


def _resolve_channel(data):
    requested = (data.get("channel") or "email").lower()
    if requested == "auto":
        payload = data.get("payload") or {}
        return NotificationEvent.Channel.SMS if payload.get("country") == "NG" else NotificationEvent.Channel.EMAIL
    if requested not in NotificationEvent.Channel.values:
        raise ValueError("Channel must be email, sms, push, or auto.")
    return requested


def _create_notification_event(data):
    tenant = ensure_demo_data()
    channel = _resolve_channel(data)
    recipient = (data.get("recipient") or "").strip()
    if not recipient:
        raise ValueError("A recipient is required.")

    template_id = data.get("templateId") or data.get("template_id")
    template_query = NotificationTemplate.objects.filter(tenant=tenant, channel=channel, is_active=True)
    template = template_query.filter(id=template_id).first() if template_id else template_query.first()
    payload = data.get("payload") or {}
    topic = _topic_for(tenant, channel)
    priority = max(1, min(10, int(data.get("priority") or 5)))

    with transaction.atomic():
        event = NotificationEvent.objects.create(
            tenant=tenant,
            template=template,
            event_type=(data.get("eventType") or data.get("event_type") or "custom_notification").strip(),
            channel=channel,
            recipient=recipient,
            priority=priority,
            payload=payload,
            rendered_body=render_template_body(template.body if template else "", payload),
            topic=topic,
            partition=priority % 3,
            offset=_next_offset(topic),
            correlation_id=_correlation_id(),
            idempotency_key=(data.get("idempotencyKey") or "").strip(),
            request_signature=_request_signature(data),
        )
        DeliveryLog.objects.create(
            event=event,
            provider="api-gateway",
            status="accepted",
            latency_ms=12,
            correlation_id=event.correlation_id,
            response={"correlation_id": event.correlation_id, "topic": _topic_name(topic)},
        )
    return event


async def publish_notification_async(data):
    await asyncio.sleep(0.01)
    return await sync_to_async(_create_notification_event, thread_sensitive=True)(data)


def _should_fail(event):
    return "fail" in event.recipient.lower() or event.payload.get("force_fail") is True


def _process_delivery_batch(limit=6):
    ensure_demo_data()
    processed = []
    candidates = list(
        NotificationEvent.objects.filter(
            Q(status=NotificationEvent.Status.QUEUED)
            | Q(status=NotificationEvent.Status.RETRYING, next_retry_at__lte=timezone.now())
        )
        .select_related("tenant")
        .order_by("-priority", "created_at")[:limit]
    )

    for event in candidates:
        event.attempts += 1
        provider = PROVIDERS[event.channel]
        if _should_fail(event):
            if event.attempts >= event.max_attempts:
                event.status = NotificationEvent.Status.DEAD_LETTER
                event.topic = f"{event.tenant.kafka_topic_prefix}.notifications.deadletter"
                event.next_retry_at = None
                event.last_error = f"{provider} rejected message after max retries"
            else:
                backoff_index = min(event.attempts - 1, len(RETRY_BACKOFF) - 1)
                event.status = NotificationEvent.Status.RETRYING
                event.topic = f"{event.tenant.kafka_topic_prefix}.notifications.retry"
                event.next_retry_at = timezone.now() + timedelta(seconds=RETRY_BACKOFF[backoff_index])
                event.last_error = f"{provider} transient failure; retry scheduled"
        else:
            event.status = NotificationEvent.Status.SENT
            event.sent_at = timezone.now()
            event.next_retry_at = None
            event.last_error = ""

        event.offset = _next_offset(event.topic)
        event.save(
            update_fields=[
                "attempts",
                "status",
                "topic",
                "offset",
                "next_retry_at",
                "last_error",
                "sent_at",
            ]
        )
        DeliveryLog.objects.create(
            event=event,
            provider=provider,
            status=event.status,
            latency_ms=95 + event.attempts * 38,
            correlation_id=event.correlation_id,
            response={"retry": event.status == NotificationEvent.Status.RETRYING, "attempt": event.attempts},
        )
        processed.append(event)

    return processed


async def process_delivery_batch_async(limit=6):
    await asyncio.sleep(0.01)
    return await sync_to_async(_process_delivery_batch, thread_sensitive=True)(limit)


def _retry_event(event_id):
    ensure_demo_data()
    event = NotificationEvent.objects.select_related("tenant").get(pk=event_id)
    if event.status not in {NotificationEvent.Status.FAILED, NotificationEvent.Status.RETRYING, NotificationEvent.Status.DEAD_LETTER}:
        raise ValueError("Only failed, retrying, or dead-letter events can be retried.")
    event.status = NotificationEvent.Status.RETRYING
    event.topic = f"{event.tenant.kafka_topic_prefix}.notifications.retry"
    event.next_retry_at = timezone.now()
    event.last_error = "Manually replayed from operations console"
    event.save(update_fields=["status", "topic", "next_retry_at", "last_error"])
    DeliveryLog.objects.create(
        event=event,
        provider="operations-console",
        status="manual_retry",
        latency_ms=9,
        correlation_id=event.correlation_id,
        response={"operator_action": "retry"},
    )
    return event


async def retry_event_async(event_id):
    await asyncio.sleep(0)
    return await sync_to_async(_retry_event, thread_sensitive=True)(event_id)


def _replay_event(event_id):
    ensure_demo_data()
    original = NotificationEvent.objects.select_related("tenant", "template").get(pk=event_id)
    topic = _topic_for(original.tenant, original.channel)
    replay = NotificationEvent.objects.create(
        tenant=original.tenant,
        template=original.template,
        event_type=f"{original.event_type}.replay",
        channel=original.channel,
        recipient=original.recipient,
        status=NotificationEvent.Status.QUEUED,
        priority=original.priority,
        payload=original.payload,
        rendered_body=original.rendered_body,
        topic=topic,
        partition=original.partition,
        offset=_next_offset(topic),
        correlation_id=_correlation_id(),
        idempotency_key=f"replay:{original.id}:{secrets.token_hex(4)}",
        request_signature=original.request_signature,
    )
    DeliveryLog.objects.create(
        event=replay,
        provider="event-replay",
        status="queued",
        latency_ms=15,
        correlation_id=replay.correlation_id,
        response={"source_event_id": original.id},
    )
    return replay


async def replay_event_async(event_id):
    await asyncio.sleep(0)
    return await sync_to_async(_replay_event, thread_sensitive=True)(event_id)


def dashboard_snapshot():
    tenant = ensure_demo_data()
    events = NotificationEvent.objects.filter(tenant=tenant)
    total = events.count()
    sent = events.filter(status=NotificationEvent.Status.SENT).count()
    failed = events.filter(status__in=[NotificationEvent.Status.FAILED, NotificationEvent.Status.DEAD_LETTER]).count()
    retrying = events.filter(status=NotificationEvent.Status.RETRYING).count()
    queued = events.filter(status=NotificationEvent.Status.QUEUED).count()
    avg_latency = DeliveryLog.objects.filter(event__tenant=tenant).aggregate(avg=Avg("latency_ms"))["avg"] or 0
    channels = {
        item["channel"]: item["count"]
        for item in events.values("channel").annotate(count=Count("id"))
    }

    topic_rows = []
    for topic in KAFKA_TOPICS:
        scoped = events.filter(topic__endswith=topic)
        depth = scoped.filter(status__in=[NotificationEvent.Status.QUEUED, NotificationEvent.Status.RETRYING]).count()
        topic_rows.append(
            {
                "name": topic,
                "depth": depth,
                "lag": depth * 3 + scoped.filter(status=NotificationEvent.Status.DEAD_LETTER).count(),
                "throughput": max(1, scoped.count() * 14),
            }
        )

    latest_events = [
        _event_payload(event)
        for event in events.select_related("template").order_by("-created_at")[:25]
    ]

    return {
        "tenant": {"name": tenant.name, "slug": tenant.slug, "rateLimit": tenant.rate_limit_per_minute},
        "metrics": {
            "total": total,
            "sent": sent,
            "failed": failed,
            "queued": queued,
            "retrying": retrying,
            "deadLetter": events.filter(status=NotificationEvent.Status.DEAD_LETTER).count(),
            "deliveryRate": round((sent / total) * 100, 1) if total else 0,
            "errorRate": round((failed / total) * 100, 1) if total else 0,
            "avgLatencyMs": round(avg_latency, 1),
            "throughput": total * 18 + queued * 9,
        },
        "channels": {
            "email": channels.get(NotificationEvent.Channel.EMAIL, 0),
            "sms": channels.get(NotificationEvent.Channel.SMS, 0),
            "push": channels.get(NotificationEvent.Channel.PUSH, 0),
        },
        "topics": topic_rows,
        "events": latest_events,
        "templates": [_template_payload(template) for template in NotificationTemplate.objects.filter(tenant=tenant)],
        "workers": [
            {"name": "email-worker-a", "status": "healthy", "processed": sent + 32, "lag": topic_rows[0]["lag"]},
            {"name": "sms-worker-b", "status": "healthy", "processed": sent + 18, "lag": topic_rows[1]["lag"]},
            {"name": "push-worker-c", "status": "degraded" if retrying else "healthy", "processed": sent + 9, "lag": topic_rows[2]["lag"]},
        ],
        "dlq": latest_events if failed else [],
    }
