from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BlogCategoryViewSet, BlogArticleViewSet

router = DefaultRouter()
router.register(r"categories", BlogCategoryViewSet)
router.register(r"articles", BlogArticleViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
