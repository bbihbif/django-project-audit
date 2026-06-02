# Distributed Scraper Implementation

This folder contains the new scraper application:

- `backend/` - FastAPI API, queue controls, worker controls, results, CSV export, and WebSocket updates.
- `frontend/` - Next.js + React + Tailwind cockpit for dashboard, job creation, job monitoring, results, workers, and admin settings.

## Run Backend

```powershell
.\.venv\Scripts\uvicorn.exe scraper_mvp.backend.app.main:app --host 127.0.0.1 --port 9000
```

## Run Frontend

```powershell
cd scraper_mvp/frontend
npm install
npm run dev -- --hostname 127.0.0.1 --port 3000
```

The frontend expects:

- API: `http://127.0.0.1:9000`
- WebSocket: `ws://127.0.0.1:9000/ws`

For production preview:

```powershell
npm run build
npm run start -- --hostname 127.0.0.1 --port 3001
```

## Production Upgrade Path

The local FastAPI backend currently uses an in-memory store so the app is immediately runnable. The clean replacement path is:

- replace `backend/app/database/store.py` with MongoDB repositories
- move simulated job ticks into Celery tasks
- connect Celery to Redis or RabbitMQ
- persist workers, logs, failed URLs, and scraped results in MongoDB
- keep the frontend API contracts the same
