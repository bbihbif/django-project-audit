from django.contrib import admin

from .models import AccessLog, FileAsset, FileMetadata, ProcessingJob, ShareLink, StorageBucket, UploadChunk


@admin.register(StorageBucket)
class StorageBucketAdmin(admin.ModelAdmin):
    list_display = ("bucket_name", "provider", "region", "created_at")
    search_fields = ("bucket_name", "provider", "region")


@admin.register(FileAsset)
class FileAssetAdmin(admin.ModelAdmin):
    list_display = ("original_name", "mime_type", "size", "status", "completed_chunks", "chunk_count", "created_at")
    list_filter = ("status", "mime_type", "bucket")
    search_fields = ("original_name", "storage_key", "upload_id", "checksum")


@admin.register(FileMetadata)
class FileMetadataAdmin(admin.ModelAdmin):
    list_display = ("file", "width", "height", "duration_seconds", "codec", "compression_ratio")
    search_fields = ("file__original_name", "codec")


@admin.register(UploadChunk)
class UploadChunkAdmin(admin.ModelAdmin):
    list_display = ("file", "index", "size", "received_at")
    search_fields = ("file__original_name", "file__upload_id", "checksum")


@admin.register(ProcessingJob)
class ProcessingJobAdmin(admin.ModelAdmin):
    list_display = ("file", "job_type", "status", "progress", "worker_name", "attempts", "updated_at")
    list_filter = ("job_type", "status")
    search_fields = ("file__original_name", "worker_name")


@admin.register(ShareLink)
class ShareLinkAdmin(admin.ModelAdmin):
    list_display = ("file", "token", "expires_at", "downloads", "max_downloads", "created_at")
    search_fields = ("file__original_name", "token")


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ("file", "action", "allowed", "ip_address", "timestamp")
    list_filter = ("allowed", "action")
    search_fields = ("file__original_name", "user_agent", "ip_address")
