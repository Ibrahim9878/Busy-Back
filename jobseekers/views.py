from rest_framework import viewsets, filters, permissions
from django_filters.rest_framework import DjangoFilterBackend
from .models import JobSeekerProfile
from .serializers import JobSeekerProfileSerializer


class JobSeekerViewSet(viewsets.ModelViewSet):
    queryset = JobSeekerProfile.objects.select_related("user").filter(is_visible=True)
    serializer_class = JobSeekerProfileSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["city", "gender"]
    search_fields = ["profession", "user__email", "user__first_name", "user__last_name"]

    def get_permissions(self):
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        if self.action == "list":
            return self.queryset
        user = self.request.user
        if user.is_authenticated and hasattr(user, "jobseeker_profile"):
            return JobSeekerProfile.objects.filter(user=user)
        return self.queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
