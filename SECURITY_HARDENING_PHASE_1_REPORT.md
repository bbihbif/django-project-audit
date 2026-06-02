# Security Hardening Phase 1 Report

Date: 2026-06-01

Scope: DRF APIViews, ViewSets, and API-shaped function views. No serializers, models, business logic, or folder structure were changed. JWT authentication remains configured through `rest_framework_simplejwt.authentication.JWTAuthentication`.

## Permission Matrix

| Endpoint | Audited current permission | Recommended/applied permission |
| --- | --- | --- |
| `GET /api/v1/portfolio/` | `AllowAny` | `AllowAny` |
| `POST /business-landing/api/v1/bookings/` | `AllowAny` | `AllowAny` |
| `GET /flash-sale/api/v1/state/` | `AllowAny` | `AllowAny` |
| `GET /flash-sale/api/v1/products/`, `GET /flash-sale/api/v1/products/{id}/` | `AllowAny` | `AllowAny` |
| `POST /flash-sale/api/v1/signup/` | `AllowAny` | `AllowAny` |
| `/flash-sale/api/v1/cart-items/` route family | `IsAuthenticated` | `IsAuthenticated` |
| `/flash-sale/api/v1/orders/` route family | `IsAuthenticated` | `IsAuthenticated` |
| `POST /flash-sale/api/v1/cart/add/` | `IsAuthenticated` | `IsAuthenticated` |
| `POST /flash-sale/api/v1/checkout/` | `IsAuthenticated` | `IsAuthenticated` |
| `POST /flash-sale/api/v1/timers/` | `IsAdminUser` | `IsAdminUser` |
| `GET /flash-sale/api/state/` | Public Django view | `AllowAny` |
| `POST /flash-sale/api/signup/` | Public Django view | `AllowAny` |
| `POST /flash-sale/api/login/` | Public Django view | `AllowAny` |
| `POST /flash-sale/api/logout/` | Public Django view | `IsAuthenticated` |
| `POST /flash-sale/api/cart/add/` | Inline authenticated check | `IsAuthenticated` |
| `POST /flash-sale/api/cart/remove/` | Inline authenticated check | `IsAuthenticated` |
| `POST /flash-sale/api/checkout/` | Inline authenticated check | `IsAuthenticated` |
| `POST /flash-sale/api/timers/` | Inline staff check | `IsAdminUser` |
| `GET /file-processing/api/v1/state/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `/file-processing/api/v1/buckets/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/file-processing/api/v1/files/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/file-processing/api/v1/jobs/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/file-processing/api/v1/chunks/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/file-processing/api/v1/shares/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/file-processing/api/v1/access-logs/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `POST /file-processing/api/v1/uploads/session/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `POST /file-processing/api/v1/uploads/{upload_id}/chunks/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `POST /file-processing/api/v1/process/` | `AllowAny` via DRF default | `IsAdminUser` |
| `POST /file-processing/api/v1/files/{file_id}/share/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `GET /file-processing/api/state/` | Public Django view | `IsAuthenticated` |
| `POST /file-processing/api/uploads/session/` | Public Django view | `IsAuthenticated` |
| `POST /file-processing/api/uploads/{upload_id}/chunks/` | Public Django view | `IsAuthenticated` |
| `POST /file-processing/api/process/` | Public Django view | `IsAdminUser` |
| `POST /file-processing/api/files/{file_id}/share/` | Public Django view | `IsAuthenticated` |
| `GET /learning-tracker/api/v1/state/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `/learning-tracker/api/v1/profiles/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/learning-tracker/api/v1/sessions/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/learning-tracker/api/v1/goals/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `/learning-tracker/api/v1/resources/` route family | `AllowAny` via DRF default | `IsAuthenticated` |
| `POST /learning-tracker/api/v1/sessions/create/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `POST /learning-tracker/api/v1/goals/{goal_id}/toggle/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `GET /learning-tracker/api/state/` | Public Django view | `IsAuthenticated` |
| `POST /learning-tracker/api/sessions/` | Public Django view | `IsAuthenticated` |
| `POST /learning-tracker/api/goals/{goal_id}/toggle/` | Public Django view | `IsAuthenticated` |
| `GET /notification-engine/api/v1/state/` | `AllowAny` via DRF default | `IsAdminUser` |
| `/notification-engine/api/v1/tenants/` route family | `AllowAny` via DRF default | `IsAdminUser` |
| `/notification-engine/api/v1/templates/` route family | `AllowAny` via DRF default | `IsAdminUser` |
| `/notification-engine/api/v1/events/` route family | `AllowAny` via DRF default | `IsAdminUser` |
| `/notification-engine/api/v1/delivery-logs/` route family | `AllowAny` via DRF default | `IsAdminUser` |
| `/notification-engine/api/v1/webhooks/` route family | `AllowAny` via DRF default | `IsAdminUser` |
| `/notification-engine/api/v1/api-keys/` route family | `AllowAny` via DRF default | `IsAdminUser` |
| `POST /notification-engine/api/v1/notifications/send/` | `AllowAny` via DRF default | `IsAuthenticated` |
| `POST /notification-engine/api/v1/workers/tick/` | `AllowAny` via DRF default | `IsAdminUser` |
| `POST /notification-engine/api/v1/events/{event_id}/retry/` | `AllowAny` via DRF default | `IsAdminUser` |
| `POST /notification-engine/api/v1/events/{event_id}/replay/` | `AllowAny` via DRF default | `IsAdminUser` |
| `GET /notification-engine/api/state/` | Public Django view | `IsAdminUser` |
| `POST /notification-engine/api/notifications/send/` | Public Django view | `IsAuthenticated` |
| `POST /notification-engine/api/workers/tick/` | Public Django view | `IsAdminUser` |
| `POST /notification-engine/api/events/{event_id}/retry/` | Public Django view | `IsAdminUser` |
| `POST /notification-engine/api/events/{event_id}/replay/` | Public Django view | `IsAdminUser` |
| `GET /scraper/api/v1/state/` | `IsAdminUser` | `IsAdminUser` |
| `/scraper/api/v1/jobs/` route family | `IsAdminUser` | `IsAdminUser` |
| `/scraper/api/v1/results/` route family | `IsAdminUser` | `IsAdminUser` |
| `/scraper/api/v1/workers/` route family | `IsAdminUser` | `IsAdminUser` |
| `/scraper/api/v1/logs/` route family | `IsAdminUser` | `IsAdminUser` |
| `POST /scraper/api/v1/jobs/advance/` | `IsAdminUser` | `IsAdminUser` |
| `GET /scraper/api/state/` | Public Django view | `IsAdminUser` |
| `POST /scraper/api/jobs/create/` | Public Django view | `IsAdminUser` |
| `POST /scraper/api/jobs/advance/` | Public Django view | `IsAdminUser` |

## Permission Changes Applied

- Added explicit `IsAuthenticated` permissions to file-processing user/file/upload/share APIs.
- Added explicit `IsAdminUser` permissions to file-processing queue processing.
- Added explicit `IsAuthenticated` permissions to learning tracker APIs.
- Added explicit `IsAdminUser` permissions to notification management, worker, retry, and replay APIs.
- Added explicit `IsAuthenticated` permission to notification send APIs.
- Added DRF `@api_view` and `@permission_classes` wrappers to legacy JSON API views so JWT/session authentication is evaluated consistently.
- Added explicit `IsAdminUser` permissions to legacy scraper control APIs.
- Added explicit DRF permissions to legacy flash-sale JSON APIs, preserving public state/signup/login while protecting logout, cart, checkout, and timer management.
- Updated tests to authenticate protected API calls with normal or staff users as appropriate.

## Verification

- `python manage.py check` using the system Python failed because that interpreter does not have `rest_framework` installed.
- `.venv\Scripts\python.exe manage.py check` passed with no issues.
- `.venv\Scripts\python.exe manage.py test` passed: 30 tests OK.
