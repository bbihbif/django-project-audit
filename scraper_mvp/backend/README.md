# Scraper Backend

FastAPI control plane for the distributed scraping project.

## Run

```powershell
.\.venv\Scripts\uvicorn.exe scraper_mvp.backend.app.main:app --reload --port 9000
```

## Current Local Backend

- `POST /jobs/create`
- `GET /jobs`
- `GET /jobs/{id}`
- `DELETE /jobs/{id}`
- `GET /workers`
- `POST /workers/{id}/restart`
- `POST /workers/{id}/pause`
- `GET /results/{jobId}`
- `GET /results/export/csv?jobId=...`
- `GET /dashboard`
- `PATCH /admin/settings`
- `POST /admin/queue/pause`
- `POST /admin/queue/resume`
- `POST /admin/queue/clear`
- `WS /ws`

This local backend uses an in-memory store so the UI and API can be tested immediately. Replace `database/store.py` with MongoDB repositories and wire Celery/RabbitMQ workers when moving toward production deployment.
