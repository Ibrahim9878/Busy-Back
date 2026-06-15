from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("jobs.urls")),
    path("api/", include("companies.urls")),
    path("api/", include("jobseekers.urls")),
    path("api/blog/", include("blog.urls")),
    path("api/", include("professions.urls")),
    path("api/contact/", include("contact.urls")),
    path("api/pricing/", include("pricing.urls")),
    path("api/headhunting/", include("headhunting.urls")),
    path("api/stats/", include("stats.urls")),
    # OpenAPI / Swagger
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
