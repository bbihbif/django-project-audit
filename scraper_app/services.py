from decimal import Decimal

from django.db.models import Count, Sum
from django.utils import timezone

from .models import ScrapeJob, ScrapeResult, ScraperLog, ScraperWorker


def ensure_demo_data():
    if ScrapeJob.objects.exists():
        return

    jobs = [
        ScrapeJob.objects.create(
            target_url="https://shop.example.com/products",
            max_pages=1200,
            crawl_depth=3,
            request_delay=Decimal("0.80"),
            selectors=["title", "price", "availability", "rating"],
            status=ScrapeJob.Status.RUNNING,
            progress=64,
            pages_scraped=768,
            failed_pages=7,
        ),
        ScrapeJob.objects.create(
            target_url="https://directory.example.com/vendors",
            max_pages=300,
            crawl_depth=2,
            request_delay=Decimal("1.20"),
            selectors=["company", "phone", "location"],
            status=ScrapeJob.Status.COMPLETED,
            progress=100,
            pages_scraped=300,
            failed_pages=2,
        ),
    ]

    for index in range(10):
        ScrapeResult.objects.create(
            job=jobs[index % 2],
            title=f"Extracted product {index + 1}",
            url=f"https://shop.example.com/products/{index + 1}",
            price=f"NGN {45000 + index * 3200:,}",
            extracted={"rating": round(4.1 + index * 0.07, 2), "in_stock": index % 3 != 0},
        )

    for name, status, job in [
        ("crawler-africa-1", ScraperWorker.Status.ACTIVE, jobs[0]),
        ("crawler-eu-2", ScraperWorker.Status.ACTIVE, jobs[0]),
        ("parser-us-1", ScraperWorker.Status.IDLE, None),
        ("proxy-rotator-1", ScraperWorker.Status.DEGRADED, jobs[0]),
    ]:
        ScraperWorker.objects.create(name=name, status=status, current_job=job)

    messages = [
        ("crawler-africa-1", "robots.txt policy loaded and respected", ScraperLog.Level.INFO, jobs[0]),
        ("crawler-eu-2", "rate limiter adjusted delay to protect target site", ScraperLog.Level.WARNING, jobs[0]),
        ("parser-us-1", "CSV export generated for completed vendor job", ScraperLog.Level.INFO, jobs[1]),
        ("proxy-rotator-1", "proxy pool health dropped below threshold", ScraperLog.Level.WARNING, jobs[0]),
    ]
    for worker, message, level, job in messages:
        ScraperLog.objects.create(worker=worker, message=message, level=level, job=job)


def _job_payload(job):
    return {
        "id": job.id,
        "targetUrl": job.target_url,
        "maxPages": job.max_pages,
        "crawlDepth": job.crawl_depth,
        "requestDelay": float(job.request_delay),
        "useProxies": job.use_proxies,
        "selectors": job.selectors,
        "status": job.status,
        "progress": job.progress,
        "pagesScraped": job.pages_scraped,
        "failedPages": job.failed_pages,
        "createdAt": timezone.localtime(job.created_at).strftime("%Y-%m-%d %H:%M:%S"),
    }


def _worker_payload(worker):
    return {
        "id": worker.id,
        "name": worker.name,
        "status": worker.status,
        "currentJob": worker.current_job_id,
        "pagesPerMinute": worker.pages_per_minute,
        "lastHeartbeat": timezone.localtime(worker.last_heartbeat).strftime("%Y-%m-%d %H:%M:%S"),
    }


def _log_payload(log):
    return {
        "id": log.id,
        "level": log.level,
        "worker": log.worker,
        "message": log.message,
        "createdAt": timezone.localtime(log.created_at).strftime("%H:%M:%S"),
    }


def _result_payload(result):
    return {
        "id": result.id,
        "title": result.title,
        "url": result.url,
        "price": result.price,
        "extracted": result.extracted,
    }


def dashboard_snapshot():
    ensure_demo_data()
    jobs = ScrapeJob.objects.all()
    stats = jobs.aggregate(total_pages=Sum("pages_scraped"), failed_pages=Sum("failed_pages"))
    running = jobs.filter(status=ScrapeJob.Status.RUNNING).count()
    completed = jobs.filter(status=ScrapeJob.Status.COMPLETED).count()
    failed = jobs.filter(status=ScrapeJob.Status.FAILED).count()
    active_workers = ScraperWorker.objects.filter(status=ScraperWorker.Status.ACTIVE).count()

    return {
        "stats": {
            "runningJobs": running,
            "completedJobs": completed,
            "failedJobs": failed,
            "pagesScraped": stats["total_pages"] or 0,
            "failedPages": stats["failed_pages"] or 0,
            "activeWorkers": active_workers,
        },
        "queue": {
            "queueLength": jobs.filter(status=ScrapeJob.Status.QUEUED).count() + running * 8,
            "pendingTasks": max(0, sum(job.max_pages - job.pages_scraped for job in jobs if job.status == ScrapeJob.Status.RUNNING)),
            "retries": stats["failed_pages"] or 0,
            "paused": False,
        },
        "jobs": [_job_payload(job) for job in jobs[:12]],
        "workers": [_worker_payload(worker) for worker in ScraperWorker.objects.select_related("current_job")],
        "logs": [_log_payload(log) for log in ScraperLog.objects.all()[:30]],
        "results": [_result_payload(result) for result in ScrapeResult.objects.select_related("job")[:20]],
        "statusCounts": {item["status"]: item["count"] for item in jobs.values("status").annotate(count=Count("id"))},
    }


def create_job(data):
    ensure_demo_data()
    selectors = data.get("selectors") or data.get("extraction_selectors") or ["title", "price", "description"]
    if isinstance(selectors, str):
        selectors = [item.strip() for item in selectors.split(",") if item.strip()]
    target_url = (data.get("targetUrl") or data.get("website_url") or "").strip()
    if not target_url.startswith(("http://", "https://")):
        raise ValueError("Enter a valid HTTP or HTTPS target URL.")

    job = ScrapeJob.objects.create(
        target_url=target_url,
        max_pages=max(10, int(data.get("maxPages") or data.get("max_pages") or 250)),
        crawl_depth=max(1, min(5, int(data.get("crawlDepth") or data.get("crawl_depth") or 2))),
        request_delay=Decimal(str(data.get("requestDelay") or data.get("request_delay") or 1)),
        use_proxies=bool(data.get("useProxies", data.get("use_proxies", True))),
        selectors=selectors,
        status=ScrapeJob.Status.QUEUED,
    )
    ScraperLog.objects.create(job=job, worker="api-gateway", message="Scraping job accepted and queued")
    return job


def advance_jobs(limit=3):
    ensure_demo_data()
    advanced = []
    jobs = ScrapeJob.objects.filter(status__in=[ScrapeJob.Status.QUEUED, ScrapeJob.Status.RUNNING]).order_by("created_at")[:limit]
    for job in jobs:
        if job.status == ScrapeJob.Status.QUEUED:
            job.status = ScrapeJob.Status.RUNNING
            ScraperLog.objects.create(job=job, worker="scheduler", message="Job assigned to worker pool")
        increment = max(5, min(22, 100 - job.progress))
        job.progress = min(100, job.progress + increment)
        job.pages_scraped = min(job.max_pages, job.pages_scraped + int(job.max_pages * (increment / 100)))
        if job.progress >= 100:
            job.status = ScrapeJob.Status.COMPLETED
            ScraperLog.objects.create(job=job, worker="exporter", message="Results indexed and CSV export prepared")
        job.save(update_fields=["status", "progress", "pages_scraped", "updated_at"])
        advanced.append(job)
    return advanced
