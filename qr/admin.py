from django.contrib import admin
from .models import EntryLog


@admin.register(EntryLog)
class EntryLogAdmin(admin.ModelAdmin):
    list_display = ("id", "member", "allowed", "reason", "created_at", "scanned_by")
    list_filter = ("allowed", "created_at")
    search_fields = ("member__user__username", "reason")
