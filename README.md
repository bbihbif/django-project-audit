# Ohanugo Stephen Django Portfolio Project

This repository is one Django portfolio with multiple polished project apps. Every project linked from the CV is served by Django, so visitors do not need a separate local frontend server to view the work.

## Run

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

## Apps

### `cv_app`

Portfolio homepage and CV. The project list, skills, profile summary, recommendation, and contact links are managed in `cv_app/views.py`.

Main URL:

```text
/
```

### `flash_sale_app`

FlashDrop storefront and inventory system. It includes user signup/login, cart persistence, checkout with row-level stock protection, order records, and an operations page where admins can reset or extend the full sale timer and individual product timers.

Main URL:

```text
/flash-sale/
```

Important files:

```text
flash_sale_app/models.py
flash_sale_app/views.py
static/js/flashdrop.js
static/css/flashdrop.css
```

### `scraper_app`

Django-served distributed scraper console. It replaces the old dead redirect to a local Next.js server and gives visitors a working interface for queue status, job creation, worker health, logs, and extracted results.

Main URL:

```text
/scraper/
```

Important files:

```text
scraper_app/models.py
scraper_app/services.py
scraper_app/views.py
static/js/scraper_console.js
static/css/scraper_console.css
```

### `notification_engine_app`

NotifyQ event-driven notification engine. It models tenants, templates, notification events, delivery logs, API keys, webhooks, retry queues, dead-letter replay, correlation IDs, and async service functions.

Main URL:

```text
/notification-engine/
```

Important files:

```text
notification_engine_app/models.py
notification_engine_app/services.py
notification_engine_app/views.py
static/js/notification_engine.js
static/css/notification_engine.css
```

### `file_processing_app`

FilePulse secure file pipeline. It models S3-style storage, presigned upload sessions, chunk tracking, processing jobs, metadata, security validation, signed share links, and audit logs.

Main URL:

```text
/file-processing/
```

Important files:

```text
file_processing_app/models.py
file_processing_app/services.py
file_processing_app/views.py
static/js/file_processing.js
static/css/file_processing.css
```

### `business_landing_app`

G1 Driving School landing page. This is a standalone HTML/CSS/JavaScript business site with mobile navigation, package sections, booking validation, WhatsApp handoff, testimonials, contact details, map embed, FAQ accordion, and responsive layout.

Main URL:

```text
/business-landing/
```

Important files:

```text
templates/business_landing_app/overview.html
```

### `learning_tracker_app`

Django learning tracker. It includes learning sessions, weekly goals, resources, profile XP/rank, streak calculation, dashboard aggregation, goal toggles, draft autosave, Pomodoro timer, and JSON APIs.

Main URL:

```text
/learning-tracker/
```

Important files:

```text
learning_tracker_app/models.py
learning_tracker_app/services.py
learning_tracker_app/views.py
static/js/learning_tracker.js
static/css/learning_tracker.css
```

## Supporting Implementation Folders

```text
flash_sale_app/api/
```

Standalone FastAPI checkout service code for the flash-sale architecture.

```text
scraper_mvp/
```

Standalone FastAPI/Next.js implementation code for the scraper architecture. The public CV route now uses `scraper_app`, so visitors never depend on this local development server.

## Tests

Run:

```powershell
python manage.py check
python manage.py test
```

Current coverage checks page loading, CV project links, FlashDrop auth/cart/timer APIs, NotifyQ event APIs, FilePulse upload/share APIs, ScrapeCore job APIs, G1 landing booking UI, and Learning Tracker backend behavior.

## Before Sharing

Update these placeholders in `cv_app/views.py`:

```text
github
linkedin
```

Use your real public GitHub and LinkedIn profile links before sending the CV.
