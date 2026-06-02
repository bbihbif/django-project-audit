from django.contrib import admin

from .models import ScrapeJob, ScrapeResult, ScraperLog, ScraperWorker


@admin.register(ScrapeJob)
class ScrapeJobAdmin(admin.ModelAdmin):
    list_display = ("target_url", "status", "progress", "pages_scraped", "failed_pages", "created_at")
    list_filter = ("status", "use_proxies")
    search_fields = ("target_url",)


@admin.register(ScrapeResult)
class ScrapeResultAdmin(admin.ModelAdmin):
    list_display = ("title", "job", "url", "created_at")
    search_fields = ("title", "url", "job__target_url")


@admin.register(ScraperWorker)
class ScraperWorkerAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "current_job", "pages_per_minute", "last_heartbeat")
    list_filter = ("status",)


@admin.register(ScraperLog)
class ScraperLogAdmin(admin.ModelAdmin):
    list_display = ("message", "level", "worker", "job", "created_at")
    list_filter = ("level",)
    search_fields = ("message", "worker")
