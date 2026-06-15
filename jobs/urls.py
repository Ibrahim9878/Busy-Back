from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, JobViewSet, JobApplicationViewSet, SavedJobViewSet

router = DefaultRouter()
router.register(r"categories", CategoryViewSet)
router.register(r"posts", JobViewSet)
router.register(r"applications", JobApplicationViewSet, basename="applications")
router.register(r"saved-jobs", SavedJobViewSet, basename="saved-jobs")

urlpatterns = [
    path("", include(router.urls)),
]
