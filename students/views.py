from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.views.decorators.http import require_POST

from .models import StudentProfile, StudentSkill
from .forms import StudentProfileForm, StudentSkillForm


def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


def is_placement_admin(user):
    return user.is_authenticated and user.role == "ADMIN"


@login_required
def admin_student_list(request):
    """
    Admin-only directory of all registered student accounts.
    Includes students who have not completed their profiles.
    Private resume files are never exposed.
    """

    if not is_placement_admin(request.user):
        raise PermissionDenied

    User = get_user_model()

    students = (
        User.objects.filter(role="STUDENT")
        .select_related("student_profile")
        .order_by("first_name", "email")
    )

    search_query = request.GET.get("q", "").strip()
    branch_filter = request.GET.get("branch", "").strip()

    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(student_profile__enrollment_number__icontains=search_query)
        )

    valid_branches = {value for value, label in StudentProfile.BRANCH_CHOICES}

    if branch_filter in valid_branches:
        students = students.filter(student_profile__branch=branch_filter)
    else:
        branch_filter = ""

    paginator = Paginator(students, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    student_rows = []

    for user in page_obj.object_list:
        profile = getattr(user, "student_profile", None)

        student_rows.append(
            {
                "user": user,
                "enrollment_number": (profile.enrollment_number if profile else ""),
                "branch": (
                    profile.get_branch_display() if profile and profile.branch else ""
                ),
                "graduation_year": (profile.graduation_year if profile else None),
                "cgpa": profile.cgpa if profile else None,
                "skill_count": (profile.student_skills.count() if profile else 0),
                "has_profile": profile is not None,
            }
        )

    return render(
        request,
        "students/admin_student_list.html",
        {
            "page_obj": page_obj,
            "students": student_rows,
            "search_query": search_query,
            "selected_branch": branch_filter,
            "branch_choices": StudentProfile.BRANCH_CHOICES,
            "total_students": paginator.count,
        },
    )


@login_required
@user_passes_test(is_student)
def profile(request):
    student, _ = StudentProfile.objects.get_or_create(user=request.user)

    skills = student.student_skills.select_related("skill")

    return render(
        request,
        "students/profile.html",
        {
            "student": student,
            "skills": skills,
        },
    )


@login_required
@user_passes_test(is_student)
def edit_profile(request):
    student, _ = StudentProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        old_photo_name = student.profile_photo.name if student.profile_photo else None

        old_resume_name = student.resume.name if student.resume else None

        form = StudentProfileForm(request.POST, request.FILES, instance=student)

        if form.is_valid():

            updated_student = form.save()

            new_photo_name = (
                updated_student.profile_photo.name
                if updated_student.profile_photo
                else None
            )

            new_resume_name = (
                updated_student.resume.name if updated_student.resume else None
            )

            if old_photo_name and old_photo_name != new_photo_name:
                student.profile_photo.storage.delete(old_photo_name)

            if old_resume_name and old_resume_name != new_resume_name:
                student.resume.storage.delete(old_resume_name)

            messages.success(request, "Profile updated successfully.")

            return redirect("student_profile")

    else:
        form = StudentProfileForm(instance=student)

    return render(
        request,
        "students/edit_profile.html",
        {
            "form": form,
            "student": student,
        },
    )


@login_required
@user_passes_test(is_student)
def add_skill(request):
    student, _ = StudentProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        form = StudentSkillForm(request.POST)

        if form.is_valid():

            student_skill = form.save(commit=False)
            student_skill.student = student

            try:
                with transaction.atomic():
                    student_skill.save()

                messages.success(request, "Skill added successfully.")

            except IntegrityError:
                messages.error(request, "This skill has already been added.")

            return redirect("student_profile")

    else:
        form = StudentSkillForm()

    return render(request, "students/add_skill.html", {"form": form})


@login_required
@user_passes_test(is_student)
@require_POST
def remove_skill(request, skill_id):

    deleted_count, _ = StudentSkill.objects.filter(
        student__user=request.user, id=skill_id
    ).delete()

    if deleted_count:
        messages.success(request, "Skill removed successfully.")

    return redirect("student_profile")


@login_required
@user_passes_test(is_student)
@require_POST
def remove_profile_photo(request):

    student, _ = StudentProfile.objects.get_or_create(user=request.user)

    if student.profile_photo:

        student.profile_photo.delete(save=True)

        messages.success(request, "Profile photo removed successfully.")

    else:

        messages.info(request, "No profile photo is currently uploaded.")

    return redirect("student_profile")


@login_required
@user_passes_test(is_student)
@require_POST
def remove_resume(request):

    student, _ = StudentProfile.objects.get_or_create(user=request.user)

    if student.resume:

        student.resume.delete(save=True)

        messages.success(request, "Resume removed successfully.")

    else:

        messages.info(request, "No resume is currently uploaded.")

    return redirect("student_profile")
