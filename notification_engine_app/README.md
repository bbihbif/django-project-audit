# Enterprise Event-Driven Notification Engine

This Django app is a backend-first portfolio implementation for a production-style notification platform.

It demonstrates:

- Tenant-isolated notification events and templates.
- Kafka-style topic routing for email, SMS, push, retry, dead-letter, and analytics events.
- Async service functions using `asyncio`, `await`, and `sync_to_async`.
- Retry backoff, dead-letter inspection, and event replay.
- Request signatures, idempotency keys, API-key records, webhook signing-secret hashes, and delivery audit logs.
- JavaScript frontend pages backed by Django JSON APIs.

Run it at:

```text
http://127.0.0.1:8000/notification-engine/
```

Useful endpoints:

```text
GET  /notification-engine/api/state/
POST /notification-engine/api/notifications/send/
POST /notification-engine/api/workers/tick/
POST /notification-engine/api/events/<id>/retry/
POST /notification-engine/api/events/<id>/replay/
```
