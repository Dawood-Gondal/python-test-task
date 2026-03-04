from django.db import models
import uuid


class Trace(models.Model):
    class Category(models.TextChoices):
        BILLING = "Billing", "Billing"
        REFUND = "Refund", "Refund"
        ACCOUNT_ACCESS = "Account Access", "Account Access"
        CANCELLATION = "Cancellation", "Cancellation"
        GENERAL_INQUIRY = "General Inquiry", "General Inquiry"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_message = models.TextField()
    bot_response = models.TextField()
    category = models.CharField(max_length=32, choices=Category.choices)
    timestamp = models.DateTimeField(auto_now_add=True)
    response_time_ms = models.IntegerField()

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        return f"{self.timestamp} - {self.category}"
