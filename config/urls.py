
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("student/", include("students.urls")),
    path("placement/companies/", include("companies.urls")),
    path("placement/jobs/", include("jobs.urls")),
    path("applications/", include("applications.urls")),
    path(
        "placement/analytics/",
        include("placement_analytics.urls"),
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
