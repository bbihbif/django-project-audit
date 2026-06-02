from fastapi import APIRouter, HTTPException, Response, status

from ..database.store import store
from ..models.schemas import JobCreate, ProxyPayload, SettingsUpdate, WorkerStatus

router = APIRouter()


@router.get("/dashboard")
async def dashboard():
    return {"stats": store.dashboard(), "queue": store.queue(), "logs": store.logs[:40]}


@router.post("/jobs/create", status_code=status.HTTP_201_CREATED)
async def create_job(payload: JobCreate):
    return store.create_job(payload)


@router.get("/jobs")
async def list_jobs():
    return store.list_jobs()


@router.get("/jobs/{job_id}")
async def get_job(job_id: str):
    job = store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    job = store.tick_job(job_id)
    return {"job": job, "failed_urls": store.failed_urls.get(job_id, []), "logs": [log for log in store.logs if log.job_id == job_id][:100]}


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(job_id: str):
    if not store.delete_job(job_id):
        raise HTTPException(status_code=404, detail="Job not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/jobs/{job_id}/retry")
async def retry_failed_urls(job_id: str):
    if job_id not in store.jobs:
        raise HTTPException(status_code=404, detail="Job not found.")
    store.failed_urls[job_id] = []
    store.add_log("Failed URLs requeued", job_id=job_id)
    return {"ok": True}


@router.get("/results/{job_id}")
async def results(job_id: str, q: str = ""):
    if job_id not in store.jobs:
        raise HTTPException(status_code=404, detail="Job not found.")
    rows = store.results.get(job_id, [])
    if q:
        rows = [row for row in rows if q.lower() in row.title.lower() or q.lower() in row.url.lower()]
    return rows


@router.get("/results/export/csv")
async def export_csv(jobId: str):
    if jobId not in store.jobs:
        raise HTTPException(status_code=404, detail="Job not found.")
    return Response(store.export_csv(jobId), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename=results-{jobId}.csv"})


@router.get("/workers")
async def workers():
    return list(store.workers.values())


@router.post("/workers/{worker_id}/restart")
async def restart_worker(worker_id: str):
    worker = store.workers.get(worker_id)
    if worker is None:
        raise HTTPException(status_code=404, detail="Worker not found.")
    store.workers[worker_id] = worker.model_copy(update={"status": WorkerStatus.active})
    store.add_log(f"{worker_id} restarted", worker=worker_id, level="warning")
    return store.workers[worker_id]


@router.post("/workers/{worker_id}/pause")
async def pause_worker(worker_id: str):
    worker = store.workers.get(worker_id)
    if worker is None:
        raise HTTPException(status_code=404, detail="Worker not found.")
    store.workers[worker_id] = worker.model_copy(update={"status": WorkerStatus.paused})
    store.add_log(f"{worker_id} paused", worker=worker_id, level="warning")
    return store.workers[worker_id]


@router.get("/admin/settings")
async def settings():
    return store.settings


@router.patch("/admin/settings")
async def update_settings(payload: SettingsUpdate):
    return store.update_settings(payload)


@router.post("/admin/queue/pause")
async def pause_queue():
    store.queue_paused = True
    store.add_log("Queue paused", level="warning")
    return store.queue()


@router.post("/admin/queue/resume")
async def resume_queue():
    store.queue_paused = False
    store.add_log("Queue resumed", level="warning")
    return store.queue()


@router.post("/admin/queue/clear")
async def clear_queue():
    store.queue_length = 0
    store.pending_tasks = 0
    store.add_log("Queue cleared", level="warning")
    return store.queue()


@router.post("/admin/proxies")
async def add_proxy(payload: ProxyPayload):
    if payload.proxy not in store.settings.proxies:
        store.settings.proxies.append(payload.proxy)
    return store.settings


@router.delete("/admin/proxies")
async def remove_proxy(proxy: str):
    store.settings.proxies = [item for item in store.settings.proxies if item != proxy]
    return store.settings
