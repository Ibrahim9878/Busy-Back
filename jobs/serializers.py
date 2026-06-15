from rest_framework import serializers
from .models import Category, Job, JobApplication, SavedJob


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class JobListSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    company_slug = serializers.CharField(source="company.slug", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    likes_count = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = [
            "id", "title", "slug", "company", "company_name", "company_slug",
            "category", "category_name", "location", "salary_min", "salary_max",
            "salary_text", "type", "experience", "is_premium", "is_high_salary",
            "is_volunteer", "views_count", "likes_count", "created_at",
        ]

    def get_likes_count(self, obj):
        return obj.likes.count()


class JobDetailSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    company_slug = serializers.CharField(source="company.slug", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    likes_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = [
            "id", "title", "slug", "company", "company_name", "company_slug",
            "category", "category_name", "location", "salary_min", "salary_max",
            "salary_text", "type", "experience", "description", "requirements",
            "about_company", "is_premium", "is_high_salary", "is_volunteer",
            "views_count", "likes_count", "is_liked", "created_at", "updated_at",
        ]
        read_only_fields = ["views_count", "created_at", "updated_at"]

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_is_liked(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.likes.filter(id=request.user.id).exists()
        return False


class JobCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        exclude = ["created_by", "likes", "slug", "views_count"]

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class JobApplicationSerializer(serializers.ModelSerializer):
    applicant_name = serializers.SerializerMethodField()
    job_title = serializers.CharField(source="job.title", read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            "id", "job", "job_title", "applicant", "applicant_name",
            "cover_letter", "cv_file", "status", "applied_at",
        ]
        read_only_fields = ["applicant", "status", "applied_at"]

    def get_applicant_name(self, obj):
        return obj.applicant.get_full_name() or obj.applicant.email


class SavedJobSerializer(serializers.ModelSerializer):
    job_detail = JobListSerializer(source="job", read_only=True)

    class Meta:
        model = SavedJob
        fields = ["id", "job", "job_detail", "saved_at"]
        read_only_fields = ["user", "saved_at"]
