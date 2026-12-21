from django.urls import path
from . import views

urlpatterns = [
    # Admin student directory
    path("admin/", views.admin_student_list, name="admin_student_list"),
    # Student profile
    path("profile/", views.profile, name="student_profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path(
        "profile/photo/remove/", views.remove_profile_photo, name="remove_profile_photo"
    ),
    path("profile/resume/remove/", views.remove_resume, name="remove_resume"),
    # Student skills
    path("profile/skills/add/", views.add_skill, name="add_skill"),
    path(
        "profile/skills/<int:skill_id>/remove/", views.remove_skill, name="remove_skill"
    ),
]
