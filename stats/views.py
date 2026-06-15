from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count
from jobs.models import Job
from companies.models import Company
from accounts.models import CustomUser


class StatsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({
            "total_jobs": Job.objects.count(),
            "active_jobs": Job.objects.filter(is_active=True).count(),
            "total_companies": Company.objects.count(),
            "total_users": CustomUser.objects.count(),
            "total_jobseekers": CustomUser.objects.filter(role="jobseeker").count(),
            "total_employers": CustomUser.objects.filter(role="employer").count(),
        })
