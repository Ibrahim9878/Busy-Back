from rest_framework import serializers
from .models import HeadhuntingRequest


class HeadhuntingRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeadhuntingRequest
        fields = [
            "id", "company_name", "contact_person", "email", "phone",
            "position_title", "requirements", "description", "plan_type",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = ["status", "created_at", "updated_at"]
