
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.views.decorators.http import require_POST

from .models import StudentProfile, StudentSkill
from .forms import StudentProfileForm, StudentSkillForm


def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


@login_required
@user_passes_test(is_student)
def profile(request):
    student, _ = StudentProfile.objects.get_or_create(
        user=request.user
    )

    skills = student.student_skills.select_related("skill")

    return render(request, "students/profile.html", {
        "student": student,
        "skills": skills,
    })


@login_required
@user_passes_test(is_student)
def edit_profile(request):
    student, _ = StudentProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        form = StudentProfileForm(
            request.POST,
            instance=student
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Profile updated successfully."
            )
            return redirect("student_profile")
    else:
        form = StudentProfileForm(instance=student)

    return render(request, "students/edit_profile.html", {
        "form": form
    })


@login_required
@user_passes_test(is_student)
def add_skill(request):
    student, _ = StudentProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        form = StudentSkillForm(request.POST)

        if form.is_valid():
            student_skill = form.save(commit=False)
            student_skill.student = student

            try:
                with transaction.atomic():
                    student_skill.save()

                messages.success(
                    request,
                    "Skill added successfully."
                )

            except IntegrityError:
                messages.error(
                    request,
                    "This skill has already been added."
                )

            return redirect("student_profile")

    else:
        form = StudentSkillForm()

    return render(request, "students/add_skill.html", {
        "form": form
    })


@login_required
@user_passes_test(is_student)
@require_POST
def remove_skill(request, skill_id):
    deleted_count, _ = StudentSkill.objects.filter(
        student__user=request.user,
        id=skill_id
    ).delete()

    if deleted_count:
        messages.success(
            request,
            "Skill removed successfully."
        )

    return redirect("student_profile")
