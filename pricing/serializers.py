from rest_framework import serializers
from .models import PricingPlan, Order


class PricingPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = PricingPlan
        fields = "__all__"


class OrderSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="plan.name", read_only=True)

    class Meta:
        model = Order
        fields = ["id", "user", "plan", "plan_name", "amount", "status", "created_at", "paid_at"]
        read_only_fields = ["user", "status", "created_at", "paid_at"]
