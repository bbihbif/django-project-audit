from rest_framework import serializers

from .models import AccessLog, FileAsset, FileMetadata, ProcessingJob, ShareLink, StorageBucket, UploadChunk
from .services import validate_upload


class StorageBucketSerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageBucket
        fields = "__all__"


class FileMetadataSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileMetadata
        fields = ["width", "height", "duration_seconds", "codec", "bitrate", "compression_ratio", "exif", "extracted_at"]


class FileAssetSerializer(serializers.ModelSerializer):
    metadata = FileMetadataSerializer(read_only=True)

    class Meta:
        model = FileAsset
        fields = [
            "id",
            "bucket",
            "upload_id",
            "original_name",
            "storage_key",
            "mime_type",
            "size",
            "checksum",
            "status",
            "chunk_size",
            "chunk_count",
            "completed_chunks",
            "risk_score",
            "rejection_reason",
            "metadata",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ProcessingJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessingJob
        fields = "__all__"
        read_only_fields = fields


class UploadChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadChunk
        fields = "__all__"
        read_only_fields = fields


class ShareLinkSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = ShareLink
        fields = ["id", "file", "token", "url", "expires_at", "max_downloads", "downloads", "created_at"]
        read_only_fields = fields

    def get_url(self, obj):
        return f"/file-processing/share/{obj.token}/"


class AccessLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessLog
        fields = "__all__"
        read_only_fields = fields


class UploadSessionSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=220)
    mimeType = serializers.CharField(max_length=120)
    size = serializers.IntegerField(min_value=1)
    checksum = serializers.CharField(max_length=128, required=False, allow_blank=True)
    chunkSize = serializers.IntegerField(min_value=1024, required=False)

    def validate(self, attrs):
        validate_upload(attrs["name"], attrs["mimeType"], attrs["size"])
        return attrs


class UploadChunkInputSerializer(serializers.Serializer):
    index = serializers.IntegerField(min_value=0)
    size = serializers.IntegerField(min_value=1, required=False)
    checksum = serializers.CharField(max_length=128, required=False, allow_blank=True)


class ShareLinkCreateSerializer(serializers.Serializer):
    expiresMinutes = serializers.IntegerField(min_value=5, max_value=10080, required=False)
    maxDownloads = serializers.IntegerField(min_value=1, required=False)
    password = serializers.CharField(required=False, allow_blank=True, write_only=True)
