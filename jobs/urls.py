
from django.urls import path
from . import views

urlpatterns = [
    path("", views.job_list, name="job_list"),
    path("add/", views.job_create, name="job_create"),
    path("<int:job_id>/edit/", views.job_edit, name="job_edit"),
    path("<int:job_id>/delete/", views.job_delete, name="job_delete"),
    path("browse/", views.student_job_list, name="student_job_list"),
    path("<int:job_id>/view/", views.student_job_detail, name="student_job_detail"),
]
