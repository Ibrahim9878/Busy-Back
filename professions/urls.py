from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProfessionViewSet

router = DefaultRouter()
router.register(r"professions", ProfessionViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
