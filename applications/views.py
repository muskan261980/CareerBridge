
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ApplicationStatusForm
from .models import Application, ApplicationStatusHistory, Notification
from .services import update_application_status as record_status_change

from students.models import StudentProfile
from jobs.models import Job
from jobs.services.eligibility import evaluate_eligibility
from django.views.decorators.http import require_POST

def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


def is_placement_admin(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.role == "ADMIN"
        )
    )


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
        messages.error(
            request,
            "The application deadline has passed.",
        )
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

    eligibility = evaluate_eligibility(
        student_profile,
        job,
    )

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

            application = Application.objects.create(
                student=student_profile,
                job=job,
            )

            ApplicationStatusHistory.objects.create(
                application=application,
                previous_status="",
                new_status=Application.Status.APPLIED,
                changed_by=request.user,
                remarks="Application submitted.",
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
        .prefetch_related("status_history__changed_by")
        .order_by("-applied_at")
    )

    return render(
        request,
        "applications/my_applications.html",
        {
            "applications": applications,
        },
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

            record_status_change(
                application=application,
                new_status=form.cleaned_data["status"],
                changed_by=request.user,
                remarks=form.cleaned_data["remarks"],
            )

            messages.success(
                request,
                "Application status updated successfully.",
            )

            return redirect("admin_application_list")

    else:
        form = ApplicationStatusForm(
            instance=application,
        )

    return render(
        request,
        "applications/update_application.html",
        {
            "form": form,
            "application": application,
        },
    )


@login_required
@user_passes_test(is_student)
def student_notifications(request):

    notifications = (
        Notification.objects
        .filter(recipient=request.user)
        .select_related("application__job__company")
        .order_by("-created_at")
    )

    unread_count = notifications.filter(is_read=False).count()

    return render(
        request,
        "applications/notifications.html",
        {
            "notifications": notifications,
            "unread_count": unread_count,
        },
    )


@login_required
@user_passes_test(is_student)
@require_POST
def mark_notification_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        pk=notification_id,
        recipient=request.user,
    )

    notification.is_read = True
    notification.save(update_fields=["is_read"])

    messages.success(request, "Notification marked as read.")

    return redirect("student_notifications")


@login_required
@user_passes_test(is_student)
@require_POST
def mark_all_notifications_read(request):

    Notification.objects.filter(
        recipient=request.user,
        is_read=False,
    ).update(is_read=True)

    messages.success(request, "All notifications marked as read.")

    return redirect("student_notifications")
