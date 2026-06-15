from rest_framework import serializers
from .models import Company


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            "id", "name", "slug", "industry", "city", "logo", "website",
            "description", "founded_year", "employee_count", "is_verified",
            "created_at",
        ]
        read_only_fields = ["slug", "created_at"]
