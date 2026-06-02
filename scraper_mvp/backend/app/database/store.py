from __future__ import annotations

import csv
import io
import random
from datetime import datetime, timezone
from uuid import uuid4

from ..models.schemas import (
    DashboardStats,
    FailedUrl,
    JobCreate,
    JobRead,
    JobStatus,
    LogEntry,
    QueueStatus,
    ScrapedResult,
    SettingsRead,
    SettingsUpdate,
    WorkerRead,
    WorkerStatus,
)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class InMemoryScraperStore:
    def __init__(self) -> None:
        self.jobs: dict[str, JobRead] = {}
        self.results: dict[str, list[ScrapedResult]] = {}
        self.failed_urls: dict[str, list[FailedUrl]] = {}
        self.logs: list[LogEntry] = []
        self.queue_paused = False
        self.pending_tasks = 91
        self.queue_length = 243
        self.settings = SettingsRead(
            global_delay=1.0,
            max_retries=4,
            timeout_duration=20,
            proxy_rotation=True,
            proxies=["http://proxy-1.local:8080", "http://proxy-2.local:8080"],
        )
        self.workers: dict[str, WorkerRead] = {
            f"worker-{index}": WorkerRead(
                id=f"worker-{index}",
                status=WorkerStatus.active if index <= 3 else WorkerStatus.idle,
                tasks_processed=random.randint(1_000, 12_000),
                current_job_id=None,
                last_seen=now_utc(),
            )
            for index in range(1, 7)
        }
        self._seed()

    def _seed(self) -> None:
        for message in ["Worker-2 scraped page 21", "Proxy switched", "Retry successful"]:
            self.add_log(message, worker="worker-2")

    def add_log(self, message: str, job_id: str | None = None, worker: str | None = None, level: str = "info") -> LogEntry:
        entry = LogEntry(id=str(uuid4()), timestamp=now_utc(), level=level, message=message, job_id=job_id, worker=worker)
        self.logs.insert(0, entry)
        self.logs = self.logs[:250]
        return entry

    def create_job(self, payload: JobCreate) -> JobRead:
        job_id = str(uuid4())[:8]
        active_workers = sum(1 for worker in self.workers.values() if worker.status == WorkerStatus.active)
        job = JobRead(
            id=job_id,
            website_url=str(payload.website_url),
            status=JobStatus.running,
            progress=0,
            max_pages=payload.max_pages,
            crawl_depth=payload.crawl_depth,
            request_delay=payload.request_delay,
            use_proxies=payload.use_proxies,
            extraction_selectors=payload.extraction_selectors,
            pages_scraped=0,
            pages_failed=0,
            retries=0,
            workers_active=active_workers,
            created_at=now_utc(),
            updated_at=now_utc(),
        )
        self.jobs[job_id] = job
        self.results[job_id] = []
        self.failed_urls[job_id] = []
        self.queue_length += payload.max_pages
        self.pending_tasks += payload.max_pages
        self.add_log(f"Job {job_id} created for {payload.website_url}", job_id=job_id)
        return job

    def get_job(self, job_id: str) -> JobRead | None:
        return self.jobs.get(job_id)

    def list_jobs(self) -> list[JobRead]:
        return sorted(self.jobs.values(), key=lambda job: job.created_at, reverse=True)

    def delete_job(self, job_id: str) -> bool:
        if job_id not in self.jobs:
            return False
        del self.jobs[job_id]
        self.results.pop(job_id, None)
        self.failed_urls.pop(job_id, None)
        self.add_log(f"Job {job_id} deleted", job_id=job_id, level="warning")
        return True

    def tick_job(self, job_id: str) -> JobRead:
        job = self.jobs[job_id]
        if job.status not in {JobStatus.running, JobStatus.pending} or self.queue_paused:
            return job

        increment = random.randint(8, 28)
        pages_scraped = min(job.max_pages, job.pages_scraped + increment)
        pages_failed = job.pages_failed + (1 if random.random() < 0.18 else 0)
        retries = job.retries + (1 if random.random() < 0.25 else 0)
        progress = min(100, int((pages_scraped / job.max_pages) * 100))
        status = JobStatus.completed if progress >= 100 else JobStatus.running
        updated = job.model_copy(
            update={
                "pages_scraped": pages_scraped,
                "pages_failed": pages_failed,
                "retries": retries,
                "progress": progress,
                "status": status,
                "updated_at": now_utc(),
            }
        )
        self.jobs[job_id] = updated
        self.queue_length = max(0, self.queue_length - increment)
        self.pending_tasks = max(0, self.pending_tasks - increment)
        self._append_result(updated)
        if pages_failed > job.pages_failed:
            self.failed_urls[job_id].append(
                FailedUrl(id=str(uuid4()), job_id=job_id, url=f"{job.website_url}failed-{pages_failed}", error="Timeout", retries=retries)
            )
            self.add_log("Retrying blocked URL", job_id=job_id, worker="worker-3", level="warning")
        else:
            self.add_log(f"Scraped {increment} pages", job_id=job_id, worker="worker-2")
        return updated

    def _append_result(self, job: JobRead) -> None:
        result = ScrapedResult(
            id=str(uuid4()),
            job_id=job.id,
            title=f"Product page {job.pages_scraped}",
            price=f"${random.randint(19, 999)}",
            url=f"{job.website_url}item-{job.pages_scraped}",
            description="Extracted by the scraper worker simulation.",
            scraped_at=now_utc(),
        )
        self.results[job.id].append(result)

    def dashboard(self) -> DashboardStats:
        jobs = list(self.jobs.values())
        return DashboardStats(
            running_jobs=sum(1 for job in jobs if job.status == JobStatus.running),
            completed_jobs=sum(1 for job in jobs if job.status == JobStatus.completed),
            failed_jobs=sum(1 for job in jobs if job.status == JobStatus.failed),
            total_pages_scraped=sum(job.pages_scraped for job in jobs),
            active_workers=sum(1 for worker in self.workers.values() if worker.status == WorkerStatus.active),
        )

    def queue(self) -> QueueStatus:
        return QueueStatus(queue_length=self.queue_length, pending_tasks=self.pending_tasks, retries=sum(job.retries for job in self.jobs.values()), paused=self.queue_paused)

    def export_csv(self, job_id: str) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["title", "price", "url", "description", "scraped_at"])
        for result in self.results.get(job_id, []):
            writer.writerow([result.title, result.price, result.url, result.description, result.scraped_at.isoformat()])
        return buffer.getvalue()

    def update_settings(self, payload: SettingsUpdate) -> SettingsRead:
        self.settings = self.settings.model_copy(update=payload.model_dump(exclude_none=True))
        self.add_log("Admin settings updated", level="warning")
        return self.settings


store = InMemoryScraperStore()
