
from django.urls import path

from . import views


urlpatterns = [
    path(
        "my/",
        views.my_applications,
        name="my_applications",
    ),
    path(
        "<int:job_id>/apply/",
        views.apply_for_job,
        name="apply_for_job",
    ),
    path(
        "admin/",
        views.admin_application_list,
        name="admin_application_list",
    ),
    path(
        "admin/<int:application_id>/update/",
        views.update_application_status,
        name="update_application_status",
    ),
]
