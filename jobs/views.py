from rest_framework import viewsets, filters, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count
from django.conf import settings
from .models import Category, Job, JobApplication, SavedJob
from .serializers import (
    CategorySerializer,
    JobListSerializer,
    JobDetailSerializer,
    JobCreateSerializer,
    JobApplicationSerializer,
    SavedJobSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.select_related("company", "category").filter(is_active=True)
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category__slug", "type", "location", "is_premium", "is_volunteer", "is_high_salary"]
    search_fields = ["title", "company__name", "description"]
    ordering_fields = ["created_at", "title", "salary_min"]

    def get_serializer_class(self):
        if self.action == "list":
            return JobListSerializer
        if self.action in ("create", "update", "partial_update"):
            return JobCreateSerializer
        return JobDetailSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    @action(detail=True, methods=["post"])
    def like(self, request, slug=None):
        job = self.get_object()
        user = request.user
        if job.likes.filter(id=user.id).exists():
            job.likes.remove(user)
            return Response({"liked": False})
        job.likes.add(user)
        return Response({"liked": True})

    @action(detail=True, methods=["post"])
    def save(self, request, slug=None):
        job = self.get_object()
        saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
        if not created:
            saved.delete()
            return Response({"saved": False})
        return Response({"saved": True})

    @action(detail=True, methods=["post"])
    def apply(self, request, slug=None):
        job = self.get_object()
        serializer = JobApplicationSerializer(
            data={"job": job.id, **request.data},
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(applicant=request.user, job=job)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        total = Job.objects.count()
        active = Job.objects.filter(is_active=True).count()
        most_liked = (
            Job.objects.annotate(likes_count=Count("likes"))
            .order_by("-likes_count")
            .first()
        )
        return Response({
            "total": total,
            "active": active,
        })

    def create(self, request, *args, **kwargs):
        user = request.user
        limit = getattr(settings, "FREE_JOBS_LIMIT", 5)
        total_allowed = limit + user.paid_jobs_balance
        if user.free_jobs_used >= total_allowed:
            return Response(
                {"detail": "Pulsuz vakansiya limitiniz bitdi. Yeni vakansiya yerləşdirmək üçün tarif planı alın."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        user = self.request.user
        job = serializer.save(created_by=user)
        user.free_jobs_used += 1
        user.save(update_fields=["free_jobs_used"])

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.views_count += 1
        instance.save(update_fields=["views_count"])
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class JobApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "employer":
            return JobApplication.objects.filter(job__created_by=user)
        return JobApplication.objects.filter(applicant=user)

    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)


class SavedJobViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SavedJobSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SavedJob.objects.filter(user=self.request.user)
