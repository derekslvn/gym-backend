from django.db import models
from django.contrib.auth.models import User
from users.models import Member


class EntryLog(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="entries")
    scanned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scanned_entries",
    )
    allowed = models.BooleanField(default=False)
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        # ✅ safe string
        return f"EntryLog #{self.id} - allowed={self.allowed} - {self.created_at}"
