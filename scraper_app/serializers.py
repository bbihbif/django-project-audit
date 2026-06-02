from rest_framework import serializers

from .models import ScrapeJob, ScrapeResult, ScraperLog, ScraperWorker


class ScrapeJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScrapeJob
        fields = [
            "id",
            "target_url",
            "max_pages",
            "crawl_depth",
            "request_delay",
            "use_proxies",
            "selectors",
            "status",
            "progress",
            "pages_scraped",
            "failed_pages",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["status", "progress", "pages_scraped", "failed_pages", "created_at", "updated_at"]

    def validate_crawl_depth(self, value):
        if value > 5:
            raise serializers.ValidationError("Crawl depth cannot exceed 5.")
        return value


class ScrapeResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScrapeResult
        fields = ["id", "job", "title", "url", "price", "extracted", "created_at"]
        read_only_fields = fields


class ScraperWorkerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScraperWorker
        fields = ["id", "name", "status", "current_job", "pages_per_minute", "last_heartbeat"]
        read_only_fields = fields


class ScraperLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScraperLog
        fields = ["id", "job", "worker", "level", "message", "created_at"]
        read_only_fields = fields
