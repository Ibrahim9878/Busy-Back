from django.db import models
from accounts.models import CustomUser


class HeadhuntingRequest(models.Model):
    class PlanType(models.TextChoices):
        STANDARD = "standard", "Standart"
        PREMIUM = "premium", "Premium"
        ENTERPRISE = "enterprise", "Enterprise"

    class Status(models.TextChoices):
        PENDING = "pending", "Gözləyən"
        IN_PROGRESS = "in_progress", "İcra olunur"
        COMPLETED = "completed", "Tamamlandı"
        REJECTED = "rejected", "Rədd edildi"

    company_name = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    position_title = models.CharField(max_length=255)
    requirements = models.TextField(blank=True)
    description = models.TextField(blank=True)
    plan_type = models.CharField(
        max_length=20, choices=PlanType.choices, default=PlanType.STANDARD
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    created_by = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="headhunting_requests"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.company_name} - {self.position_title}"
