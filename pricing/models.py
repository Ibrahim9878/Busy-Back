from django.db import models
from accounts.models import CustomUser


class PricingPlan(models.Model):
    class PlanID(models.TextChoices):
        STARTER = "starter", "Başlanğıc"
        PROFESSIONAL = "professional", "Professional"
        BUSINESS = "business", "Biznes"
        ENTERPRISE = "enterprise", "Enterprise"

    plan_id = models.CharField(
        max_length=20, choices=PlanID.choices, unique=True
    )
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    vacancy_count = models.CharField(max_length=50)
    premium_days = models.IntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    has_statistics = models.BooleanField(default=False)
    has_support = models.BooleanField(default=False)
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["price"]

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Gözləyən"
        PAID = "paid", "Ödənildi"
        CANCELLED = "cancelled", "Ləğv edildi"
        COMPLETED = "completed", "Tamamlandı"

    user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="orders"
    )
    plan = models.ForeignKey(
        PricingPlan, on_delete=models.SET_NULL, null=True, related_name="orders"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - {self.plan.name if self.plan else 'N/A'}"
