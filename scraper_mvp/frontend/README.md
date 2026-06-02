# Scraper Frontend

Next.js cockpit for the distributed scraper project.

## Run

```powershell
cd scraper_mvp/frontend
npm install
npm run dev
```

Set API URLs if needed:

```powershell
$env:NEXT_PUBLIC_API_BASE_URL="http://127.0.0.1:9000"
$env:NEXT_PUBLIC_WS_URL="ws://127.0.0.1:9000/ws"
```

## Pages

- `/` dashboard, stats, queue status, live activity feed
- `/jobs/create` create scraping jobs
- `/jobs/[id]` live job monitoring, failed URLs, retry
- `/results/[jobId]` searchable results and export controls
- `/workers` worker health and controls
- `/admin` queue, scraper, and proxy settings
