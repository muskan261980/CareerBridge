
from django.urls import path
from . import views


urlpatterns = [
    path(
        "profile/",
        views.profile,
        name="student_profile"
    ),

    path(
        "profile/edit/",
        views.edit_profile,
        name="edit_profile"
    ),

    path(
        "profile/photo/remove/",
        views.remove_profile_photo,
        name="remove_profile_photo"
    ),

    path(
        "profile/resume/remove/",
        views.remove_resume,
        name="remove_resume"
    ),

    path(
        "profile/skills/add/",
        views.add_skill,
        name="add_skill"
    ),

    path(
        "profile/skills/<int:skill_id>/remove/",
        views.remove_skill,
        name="remove_skill"
    ),
]
