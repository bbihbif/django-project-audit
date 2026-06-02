# Backend Development Rules

You are working on a Django backend project.

## Tech Stack

* Backend Framework: Django
* API Framework: Django REST Framework (DRF)
* Database: PostgreSQL
* Authentication: JWT
* Python version: Use existing project version
* Package manager: pip

## Architecture Rules

* Do NOT introduce Node.js, Express, NestJS, FastAPI, Flask, or any non-Django backend.
* Do NOT restructure folders unless explicitly requested.
* Preserve existing app names.
* Preserve existing URL structure whenever possible.
* Use class-based views for new endpoints.
* Keep code modular and maintainable.
* Follow Django best practices.
* Follow DRF best practices.

## Debugging Rules

* When fixing errors:

  1. Find root cause before editing code.
  2. Check models, serializers, views, urls, settings, middleware, permissions, and migrations.
  3. Do not make speculative changes.
  4. Explain every file modified.
  5. After changes, run validation commands.

## Validation Checklist

Run and verify:

```powershell
python manage.py check
python manage.py makemigrations --check
python manage.py migrate
python manage.py test
```

If server startup is required:

```powershell
python manage.py runserver
```

## Output Requirements

Before changing code:

* Explain identified issues.

After changing code:

* List files modified.
* Explain fixes.
* Report command outputs.
* Report remaining errors if any.

Never claim something works unless it has been verified by command output.
