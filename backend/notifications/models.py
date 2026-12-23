from django.conf import settings
from django.db import models


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=180)
    message = models.TextField()
    category = models.CharField(max_length=40, blank=True)
    target_url = models.CharField(max_length=500, blank=True)
    dedupe_key = models.CharField(max_length=180, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=("user", "is_read", "created_at"), name="notification_user_read_idx")]
        constraints = [models.UniqueConstraint(fields=("user", "dedupe_key"), condition=~models.Q(dedupe_key=""), name="unique_notification_dedupe_key")]

    def __str__(self):
        return f"{self.title} — {self.user.email}"
