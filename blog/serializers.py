from rest_framework import serializers
from .models import BlogCategory, BlogArticle


class BlogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogCategory
        fields = "__all__"


class BlogArticleListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = BlogArticle
        fields = [
            "id", "title", "slug", "excerpt", "category", "category_name",
            "author", "author_name", "cover_image", "published_at", "created_at",
        ]

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.email


class BlogArticleDetailSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = BlogArticle
        fields = "__all__"
        read_only_fields = ["author", "created_at", "updated_at"]

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.email
