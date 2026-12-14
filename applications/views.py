
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect,render
from django.utils import timezone
from .forms import ApplicationStatusForm
from students.models import StudentProfile
from jobs.models import Job
from jobs.services.eligibility import evaluate_eligibility

from .models import Application


def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


@login_required
@user_passes_test(is_student)
def apply_for_job(request, job_id):

    if request.method != "POST":
        return redirect("student_job_detail", job_id=job_id)

    job = get_object_or_404(
        Job,
        pk=job_id,
        status=Job.Status.OPEN,
        company__is_active=True,
    )

    if (
        job.application_deadline
        and job.application_deadline < timezone.localdate()
    ):
        messages.error(request, "The application deadline has passed.")
        return redirect("student_job_detail", job_id=job.id)

    student_profile = get_object_or_404(
        StudentProfile,
        user=request.user,
    )

    existing_application = Application.objects.filter(
        student=student_profile,
        job=job,
    ).first()

    if existing_application:
        messages.warning(
            request,
            "You have already applied for this job.",
        )
        return redirect("student_job_detail", job_id=job.id)

    eligibility = evaluate_eligibility(student_profile, job)

    if eligibility["status"] == "INCOMPLETE_PROFILE":
        messages.warning(
            request,
            "Please complete your profile before applying.",
        )
        return redirect("student_job_detail", job_id=job.id)

    if eligibility["status"] == "NOT_ELIGIBLE":
        messages.error(
            request,
            "You do not meet the eligibility requirements for this job.",
        )
        return redirect("student_job_detail", job_id=job.id)

    try:
        with transaction.atomic():
            Application.objects.create(
                student=student_profile,
                job=job,
            )

    except IntegrityError:
        messages.warning(
            request,
            "You have already applied for this job.",
        )
        return redirect("student_job_detail", job_id=job.id)

    messages.success(
        request,
        "Your application has been submitted successfully!",
    )

    return redirect("student_job_detail", job_id=job.id)


@login_required
@user_passes_test(is_student)
def my_applications(request):
    student_profile = get_object_or_404(
        StudentProfile,
        user=request.user,
    )

    applications = (
        Application.objects
        .filter(student=student_profile)
        .select_related("job", "job__company")
        .order_by("-applied_at")
    )

    return render(
        request,
        "applications/my_applications.html",
        {
            "applications": applications,
        },
    )

def is_placement_admin(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.role == "ADMIN"
        )
    )


@user_passes_test(is_placement_admin)
def admin_application_list(request):

    applications = (
        Application.objects
        .select_related(
            "student__user",
            "job__company",
        )
        .order_by("-applied_at")
    )

    return render(
        request,
        "applications/admin_application_list.html",
        {
            "applications": applications,
        },
    )


@user_passes_test(is_placement_admin)
def update_application_status(request, application_id):

    application = get_object_or_404(
        Application,
        pk=application_id,
    )

    if request.method == "POST":
        form = ApplicationStatusForm(
            request.POST,
            instance=application,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Application status updated successfully.",
            )

            return redirect("admin_application_list")

    else:
        form = ApplicationStatusForm(instance=application)

    return render(
        request,
        "applications/update_application.html",
        {
            "form": form,
            "application": application,
        },
    )

