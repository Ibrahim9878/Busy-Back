from rest_framework import serializers
from .models import JobSeekerProfile


class JobSeekerProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = JobSeekerProfile
        fields = [
            "id", "user", "full_name", "profession", "city", "age", "gender",
            "skills", "photo", "experience", "education", "languages",
            "cv_file", "is_visible", "created_at", "updated_at",
        ]
        read_only_fields = ["user", "created_at", "updated_at"]

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.email
