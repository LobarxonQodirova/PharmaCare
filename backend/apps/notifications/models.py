"""Models for in-app and email notifications."""

from django.db import models
from django.conf import settings


class Notification(models.Model):
    """In-app notification sent to a user."""

    class Level(models.TextChoices):
        INFO = "info", "Info"
        WARNING = "warning", "Warning"
        ERROR = "error", "Error"
        SUCCESS = "success", "Success"

    class Category(models.TextChoices):
        EXPIRY = "expiry", "Expiry Alert"
        LOW_STOCK = "low_stock", "Low Stock Alert"
        PRESCRIPTION = "prescription", "Prescription Update"
        SALE = "sale", "Sale Notification"
        SYSTEM = "system", "System Message"
        INSURANCE = "insurance", "Insurance Claim Update"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    level = models.CharField(
        max_length=10,
        choices=Level.choices,
        default=Level.INFO,
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.SYSTEM,
    )
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    action_url = models.CharField(
        max_length=500,
        blank=True,
        help_text="Frontend route to navigate to when clicked",
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Extra context, e.g. medicine_id, batch_id",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
        ]

    def __str__(self):
        return f"[{self.get_level_display()}] {self.title} -> {self.recipient}"

    def mark_read(self):
        from django.utils import timezone
        self.is_read = True
        self.read_at = timezone.now()
        self.save(update_fields=["is_read", "read_at"])
