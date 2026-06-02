import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..database.store import store

router = APIRouter()


@router.websocket("/ws")
async def websocket_updates(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            for job_id in list(store.jobs.keys()):
                job = store.tick_job(job_id)
                await websocket.send_json({"event": "job_updated", "job": job.model_dump(mode="json")})
            await websocket.send_json(
                {
                    "event": "dashboard_updated",
                    "stats": store.dashboard().model_dump(),
                    "queue": store.queue().model_dump(),
                    "logs": [log.model_dump(mode="json") for log in store.logs[:20]],
                    "workers": [worker.model_dump(mode="json") for worker in store.workers.values()],
                }
            )
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        return
