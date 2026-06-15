from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JobSeekerViewSet

router = DefaultRouter()
router.register(r"jobseekers", JobSeekerViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
