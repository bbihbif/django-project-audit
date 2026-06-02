from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl


class JobStatus(StrEnum):
    pending = "PENDING"
    running = "RUNNING"
    completed = "COMPLETED"
    failed = "FAILED"
    paused = "PAUSED"


class WorkerStatus(StrEnum):
    active = "ACTIVE"
    idle = "IDLE"
    paused = "PAUSED"
    offline = "OFFLINE"


class JobCreate(BaseModel):
    website_url: HttpUrl
    max_pages: int = Field(default=500, ge=1, le=100_000)
    crawl_depth: int = Field(default=2, ge=0, le=10)
    request_delay: float = Field(default=1.0, ge=0, le=60)
    use_proxies: bool = True
    extraction_selectors: list[str] = Field(default_factory=list)


class JobRead(BaseModel):
    id: str
    website_url: str
    status: JobStatus
    progress: int
    max_pages: int
    crawl_depth: int
    request_delay: float
    use_proxies: bool
    extraction_selectors: list[str]
    pages_scraped: int
    pages_failed: int
    retries: int
    workers_active: int
    created_at: datetime
    updated_at: datetime


class DashboardStats(BaseModel):
    running_jobs: int
    completed_jobs: int
    failed_jobs: int
    total_pages_scraped: int
    active_workers: int


class QueueStatus(BaseModel):
    queue_length: int
    pending_tasks: int
    retries: int
    paused: bool


class LogEntry(BaseModel):
    id: str
    timestamp: datetime
    level: str
    message: str
    job_id: str | None = None
    worker: str | None = None


class FailedUrl(BaseModel):
    id: str
    job_id: str
    url: str
    error: str
    retries: int


class ScrapedResult(BaseModel):
    id: str
    job_id: str
    title: str
    price: str | None = None
    url: str
    description: str | None = None
    scraped_at: datetime


class WorkerRead(BaseModel):
    id: str
    status: WorkerStatus
    tasks_processed: int
    current_job_id: str | None = None
    last_seen: datetime


class SettingsRead(BaseModel):
    global_delay: float
    max_retries: int
    timeout_duration: int
    proxy_rotation: bool
    proxies: list[str]


class SettingsUpdate(BaseModel):
    global_delay: float | None = Field(default=None, ge=0, le=60)
    max_retries: int | None = Field(default=None, ge=0, le=20)
    timeout_duration: int | None = Field(default=None, ge=1, le=120)
    proxy_rotation: bool | None = None


class ProxyPayload(BaseModel):
    proxy: str
