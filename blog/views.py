from rest_framework import viewsets, filters, permissions
from django_filters.rest_framework import DjangoFilterBackend
from .models import BlogCategory, BlogArticle
from .serializers import (
    BlogCategorySerializer,
    BlogArticleListSerializer,
    BlogArticleDetailSerializer,
)


class BlogCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BlogCategory.objects.all()
    serializer_class = BlogCategorySerializer
    permission_classes = [permissions.AllowAny]


class BlogArticleViewSet(viewsets.ModelViewSet):
    queryset = BlogArticle.objects.select_related("category", "author")
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category__slug"]
    search_fields = ["title", "content"]
    ordering_fields = ["published_at", "title"]

    def get_serializer_class(self):
        if self.action == "list":
            return BlogArticleListSerializer
        return BlogArticleDetailSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        if self.action == "list":
            return self.queryset.filter(is_published=True)
        return self.queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
