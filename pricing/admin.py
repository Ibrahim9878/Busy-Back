from django.contrib import admin, messages
from django.utils import timezone
from .models import PricingPlan, Order


@admin.action(description="Seçilmiş sifarişləri ödənilmiş kimi təsdiqlə və istifadəçiyə vakansiya hüququ əlavə et")
def mark_as_paid(modeladmin, request, queryset):
    for order in queryset.filter(status="pending"):
        plan = order.plan
        if not plan:
            continue
        count_str = plan.vacancy_count.lower().strip()
        if count_str == "unlimited":
            slots = 999999
        else:
            try:
                slots = int(count_str)
            except ValueError:
                slots = 1
        order.status = "paid"
        order.paid_at = timezone.now()
        order.save(update_fields=["status", "paid_at"])
        user = order.user
        user.paid_jobs_balance += slots
        user.save(update_fields=["paid_jobs_balance"])
        modeladmin.message_user(
            request,
            f"{user.email} - {slots} vakansiya hüququ əlavə edildi ({plan.name})",
            messages.SUCCESS,
        )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "plan", "amount", "status", "created_at"]
    list_filter = ["status"]
    actions = [mark_as_paid]
    readonly_fields = ["user", "plan", "amount", "status", "created_at", "paid_at"]


admin.site.register(PricingPlan)
