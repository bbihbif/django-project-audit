import asyncio
import hashlib
import hmac
import math
import re
import secrets
from datetime import timedelta

from asgiref.sync import sync_to_async
from django.db import transaction
from django.db.models import Count, Sum
from django.utils import timezone

from .models import AccessLog, FileAsset, FileMetadata, ProcessingJob, ShareLink, StorageBucket, UploadChunk


SECRET = b"secure-file-processing-demo-secret"
DEFAULT_CHUNK_SIZE = 5 * 1024 * 1024
MAX_UPLOAD_SIZE = 2 * 1024 * 1024 * 1024

ALLOWED_MIME_TYPES = {
    "image/jpeg": {".jpg", ".jpeg"},
    "image/png": {".png"},
    "image/webp": {".webp"},
    "video/mp4": {".mp4"},
    "video/quicktime": {".mov"},
    "application/pdf": {".pdf"},
}

BLOCKED_EXTENSIONS = {".exe", ".bat", ".cmd", ".js", ".sh", ".ps1", ".scr", ".dll"}


def _safe_name(name):
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip()).strip("-")
    return value[:160] or "upload.bin"


def _extension(name):
    safe = _safe_name(name)
    if "." not in safe:
        return ""
    return f".{safe.rsplit('.', 1)[1].lower()}"


def _hash(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _signed_token(value, ttl_seconds=900):
    expires = int((timezone.now() + timedelta(seconds=ttl_seconds)).timestamp())
    payload = f"{value}:{expires}"
    signature = hmac.new(SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}:{signature}"


def _bucket():
    return StorageBucket.objects.get_or_create(
        bucket_name="portfolio-media-pipeline",
        defaults={"provider": "minio", "region": "local"},
    )[0]


def validate_upload(name, mime_type, size):
    extension = _extension(name)
    if extension in BLOCKED_EXTENSIONS:
        raise ValueError("Executable and script uploads are blocked by the security policy.")
    if mime_type not in ALLOWED_MIME_TYPES:
        raise ValueError("Unsupported MIME type. Upload images, video, or PDF files.")
    if extension not in ALLOWED_MIME_TYPES[mime_type]:
        raise ValueError("File extension does not match the declared MIME type.")
    if size <= 0:
        raise ValueError("File size must be greater than zero.")
    if size > MAX_UPLOAD_SIZE:
        raise ValueError("Upload exceeds the 2 GB demo limit.")
    return extension


def _metadata_for(file):
    if file.mime_type.startswith("video/"):
        return {
            "width": 1920,
            "height": 1080,
            "duration_seconds": "148.40",
            "codec": "h264",
            "bitrate": 4800,
            "compression_ratio": "0.42",
            "exif": {"pipeline": "ffprobe", "thumbnail_frame": "00:00:07.500"},
        }
    if file.mime_type.startswith("image/"):
        return {
            "width": 1600,
            "height": 1067,
            "duration_seconds": None,
            "codec": "webp-ready",
            "bitrate": None,
            "compression_ratio": "0.58",
            "exif": {"pipeline": "pillow", "color_profile": "sRGB"},
        }
    return {
        "width": None,
        "height": None,
        "duration_seconds": None,
        "codec": "document",
        "bitrate": None,
        "compression_ratio": "0.00",
        "exif": {"pipeline": "metadata-parser"},
    }


def _enqueue_jobs(file):
    existing = set(file.jobs.values_list("job_type", flat=True))
    queue_base = ProcessingJob.objects.filter(status=ProcessingJob.Status.QUEUED).count() + 1
    for offset, job_type in enumerate(
        [
            ProcessingJob.JobType.VIRUS_SCAN,
            ProcessingJob.JobType.METADATA,
            ProcessingJob.JobType.COMPRESSION,
            ProcessingJob.JobType.THUMBNAIL,
        ],
        start=0,
    ):
        if job_type in existing:
            continue
        ProcessingJob.objects.create(file=file, job_type=job_type, queue_position=queue_base + offset)


def ensure_demo_data():
    bucket = _bucket()
    if FileAsset.objects.exists():
        return bucket

    demo_files = [
        ("launch-video.mp4", "video/mp4", 248_000_000, FileAsset.Status.PROCESSING, 6, 6),
        ("product-hero.webp", "image/webp", 3_200_000, FileAsset.Status.READY, 1, 1),
        ("quarterly-report.pdf", "application/pdf", 1_800_000, FileAsset.Status.READY, 1, 1),
    ]
    for index, (name, mime_type, size, status, chunks, completed) in enumerate(demo_files):
        upload_id = f"upl_demo_{index}"
        file = FileAsset.objects.create(
            bucket=bucket,
            upload_id=upload_id,
            original_name=name,
            storage_key=f"raw/demo/{upload_id}-{_safe_name(name)}",
            mime_type=mime_type,
            size=size,
            checksum=_hash(f"{name}:{size}"),
            status=status,
            chunk_count=chunks,
            completed_chunks=completed,
        )
        for chunk_index in range(completed):
            UploadChunk.objects.create(file=file, index=chunk_index, size=max(1, size // chunks), checksum=_hash(f"{upload_id}:{chunk_index}"))
        _enqueue_jobs(file)
        if status == FileAsset.Status.READY:
            FileMetadata.objects.create(file=file, **_metadata_for(file))
            ProcessingJob.objects.filter(file=file).update(status=ProcessingJob.Status.SUCCEEDED, progress=100, worker_name="media-worker-demo")
        AccessLog.objects.create(file=file, action="seeded", allowed=True)
    return bucket


def _file_payload(file):
    try:
        metadata = file.metadata
    except FileMetadata.DoesNotExist:
        metadata = None
    return {
        "id": file.id,
        "uploadId": file.upload_id,
        "name": file.original_name,
        "storageKey": file.storage_key,
        "mimeType": file.mime_type,
        "size": file.size,
        "status": file.status,
        "chunkCount": file.chunk_count,
        "completedChunks": file.completed_chunks,
        "riskScore": file.risk_score,
        "createdAt": timezone.localtime(file.created_at).strftime("%Y-%m-%d %H:%M:%S"),
        "metadata": None
        if metadata is None
        else {
            "width": metadata.width,
            "height": metadata.height,
            "duration": float(metadata.duration_seconds) if metadata.duration_seconds is not None else None,
            "codec": metadata.codec,
            "bitrate": metadata.bitrate,
            "compressionRatio": float(metadata.compression_ratio) if metadata.compression_ratio is not None else None,
            "exif": metadata.exif,
        },
    }


def _job_payload(job):
    return {
        "id": job.id,
        "fileId": job.file_id,
        "fileName": job.file.original_name,
        "jobType": job.job_type,
        "status": job.status,
        "progress": job.progress,
        "queuePosition": job.queue_position,
        "workerName": job.worker_name,
        "attempts": job.attempts,
        "updatedAt": timezone.localtime(job.updated_at).strftime("%Y-%m-%d %H:%M:%S"),
    }


def _share_payload(link):
    return {
        "token": link.token,
        "url": f"/file-processing/share/{link.token}/",
        "expiresAt": timezone.localtime(link.expires_at).strftime("%Y-%m-%d %H:%M:%S"),
        "maxDownloads": link.max_downloads,
        "downloads": link.downloads,
    }


def _create_upload_session(data, owner=None):
    bucket = ensure_demo_data()
    name = data.get("name") or data.get("originalName") or ""
    mime_type = data.get("mimeType") or ""
    size = int(data.get("size") or 0)
    checksum = data.get("checksum") or _hash(f"{name}:{size}:{secrets.token_hex(4)}")
    extension = validate_upload(name, mime_type, size)
    upload_id = f"upl_{secrets.token_hex(12)}"
    safe = _safe_name(name)
    chunk_size = int(data.get("chunkSize") or DEFAULT_CHUNK_SIZE)
    chunk_count = max(1, math.ceil(size / chunk_size))
    risk_score = 12 if mime_type.startswith("image/") else 22 if mime_type.startswith("video/") else 18

    file = FileAsset.objects.create(
        bucket=bucket,
        owner=owner,
        upload_id=upload_id,
        original_name=safe,
        storage_key=f"{bucket.raw_prefix}{timezone.now():%Y/%m/%d}/{upload_id}-{safe}",
        mime_type=mime_type,
        size=size,
        checksum=checksum,
        chunk_size=chunk_size,
        chunk_count=chunk_count,
        risk_score=risk_score,
    )
    AccessLog.objects.create(file=file, action="presigned_upload_created", allowed=True)
    upload_token = _signed_token(f"upload:{upload_id}:{extension}")
    return {
        "uploadUrl": f"/file-processing/api/uploads/{upload_id}/chunks/",
        "fileKey": file.storage_key,
        "uploadId": upload_id,
        "chunkSize": chunk_size,
        "chunkCount": chunk_count,
        "expiresIn": 900,
        "headers": {
            "x-upload-token": upload_token,
            "content-type": mime_type,
        },
        "file": _file_payload(file),
    }


async def create_upload_session_async(data, owner=None):
    await asyncio.sleep(0.01)
    return await sync_to_async(_create_upload_session, thread_sensitive=True)(data, owner)


def _receive_chunk(upload_id, data, owner=None):
    ensure_demo_data()
    files = FileAsset.objects.filter(upload_id=upload_id)
    if owner is not None:
        files = files.filter(owner=owner)
    file = files.get()
    if file.status not in {FileAsset.Status.UPLOADING, FileAsset.Status.UPLOADED}:
        raise ValueError("Chunks can only be attached before processing starts.")
    index = int(data.get("index") or 0)
    if index < 0 or index >= file.chunk_count:
        raise ValueError("Chunk index is outside the upload session range.")
    size = int(data.get("size") or file.chunk_size)

    with transaction.atomic():
        chunk, created = UploadChunk.objects.get_or_create(
            file=file,
            index=index,
            defaults={"size": size, "checksum": data.get("checksum") or _hash(f"{upload_id}:{index}:{size}")},
        )
        if created:
            file.completed_chunks = file.chunks.count()
            if file.completed_chunks >= file.chunk_count:
                file.status = FileAsset.Status.UPLOADED
                _enqueue_jobs(file)
            file.save(update_fields=["completed_chunks", "status", "updated_at"])
            AccessLog.objects.create(file=file, action="chunk_received", allowed=True)
    return file


async def receive_chunk_async(upload_id, data, owner=None):
    await asyncio.sleep(0.01)
    return await sync_to_async(_receive_chunk, thread_sensitive=True)(upload_id, data, owner)


def _process_queue(limit=4):
    ensure_demo_data()
    jobs = list(
        ProcessingJob.objects.select_related("file")
        .filter(status__in=[ProcessingJob.Status.QUEUED, ProcessingJob.Status.RUNNING])
        .order_by("queue_position", "created_at")[:limit]
    )
    processed = []

    for job in jobs:
        file = job.file
        if file.status not in {FileAsset.Status.REJECTED, FileAsset.Status.FAILED}:
            file.status = FileAsset.Status.PROCESSING
            file.save(update_fields=["status", "updated_at"])

        if job.status == ProcessingJob.Status.QUEUED:
            job.status = ProcessingJob.Status.RUNNING
            job.progress = max(job.progress, 30)
        else:
            job.progress = min(100, job.progress + 35)
        job.worker_name = "media-worker-a"
        job.attempts += 1
        job.log = [*job.log, {"event": job.status, "progress": job.progress, "at": timezone.now().isoformat()}]

        if job.progress >= 100:
            if job.job_type == ProcessingJob.JobType.VIRUS_SCAN and file.risk_score >= 80:
                file.status = FileAsset.Status.REJECTED
                file.rejection_reason = "Security scanner marked this upload as unsafe."
                file.save(update_fields=["status", "rejection_reason", "updated_at"])
                job.status = ProcessingJob.Status.FAILED
                job.progress = 100
            else:
                if job.job_type == ProcessingJob.JobType.METADATA:
                    FileMetadata.objects.update_or_create(file=file, defaults=_metadata_for(file))
                if job.job_type == ProcessingJob.JobType.COMPRESSION:
                    file.status = FileAsset.Status.COMPRESSED
                    file.save(update_fields=["status", "updated_at"])
                job.status = ProcessingJob.Status.SUCCEEDED

        job.log = [*job.log, {"event": job.status, "at": timezone.now().isoformat()}]
        job.save(update_fields=["status", "progress", "worker_name", "attempts", "log", "updated_at"])
        AccessLog.objects.create(file=file, action=f"job_{job.job_type}_{job.status}", allowed=True)
        processed.append(job)

        remaining = file.jobs.exclude(status=ProcessingJob.Status.SUCCEEDED).exists()
        if not remaining and file.status != FileAsset.Status.REJECTED:
            file.status = FileAsset.Status.READY
            file.save(update_fields=["status", "updated_at"])

    return processed


async def process_queue_async(limit=4):
    await asyncio.sleep(0.01)
    return await sync_to_async(_process_queue, thread_sensitive=True)(limit)


def _create_share_link(file_id, data, owner=None):
    ensure_demo_data()
    files = FileAsset.objects.filter(pk=file_id)
    if owner is not None:
        files = files.filter(owner=owner)
    file = files.get()
    if file.status != FileAsset.Status.READY:
        raise ValueError("Only ready files can be shared.")
    expires_minutes = int(data.get("expiresMinutes") or 60)
    token = f"shr_{secrets.token_urlsafe(24)}"
    password = data.get("password") or ""
    link = ShareLink.objects.create(
        file=file,
        token=token,
        expires_at=timezone.now() + timedelta(minutes=max(5, min(expires_minutes, 10080))),
        password_hash=_hash(password) if password else "",
        max_downloads=int(data.get("maxDownloads") or 10),
    )
    AccessLog.objects.create(file=file, action="share_link_created", allowed=True)
    return link


async def create_share_link_async(file_id, data, owner=None):
    await asyncio.sleep(0.01)
    return await sync_to_async(_create_share_link, thread_sensitive=True)(file_id, data, owner)


def storage_snapshot(owner=None):
    ensure_demo_data()
    files = FileAsset.objects.select_related("bucket").prefetch_related("jobs").all()
    if owner is not None:
        files = files.filter(owner=owner)
    total_storage = files.aggregate(total=Sum("size"))["total"] or 0
    status_counts = {item["status"]: item["count"] for item in files.values("status").annotate(count=Count("id"))}
    mime_counts = {item["mime_type"]: item["count"] for item in files.values("mime_type").annotate(count=Count("id"))}
    jobs = ProcessingJob.objects.select_related("file").order_by("status", "queue_position", "-updated_at")[:30]
    ready_files = files.filter(status=FileAsset.Status.READY).count()
    savings = int(total_storage * 0.31)

    return {
        "metrics": {
            "totalFiles": files.count(),
            "readyFiles": ready_files,
            "processing": status_counts.get(FileAsset.Status.PROCESSING, 0),
            "queuedJobs": ProcessingJob.objects.filter(status=ProcessingJob.Status.QUEUED, file__in=files).count(),
            "storageBytes": total_storage,
            "compressionSavingsBytes": savings,
            "activeShareLinks": ShareLink.objects.filter(file__in=files, expires_at__gt=timezone.now()).count(),
        },
        "mimeTypes": mime_counts,
        "files": [_file_payload(file) for file in files[:24]],
        "jobs": [_job_payload(job) for job in jobs],
    }


def serialize_file(file):
    return _file_payload(file)


def serialize_job(job):
    return _job_payload(job)


def serialize_share_link(link):
    return _share_payload(link)
