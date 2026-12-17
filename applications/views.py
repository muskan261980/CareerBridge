
import csv
from functools import wraps
from pathlib import Path

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import FileResponse, Http404, HttpResponse
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from companies.models import Company
from jobs.models import Job
from jobs.services.eligibility import evaluate_eligibility
from students.models import StudentProfile

from .forms import ApplicationStatusForm
from .models import Application, ApplicationStatusHistory, Notification
from .services import update_application_status as record_status_change

def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


def is_placement_admin(user):
    return (
        user.is_authenticated
        and (user.is_superuser or user.role == "ADMIN")
    )


def role_required(test_func):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not test_func(request.user):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator



def get_filtered_applications(request):
    applications = (
        Application.objects
        .select_related("student__user", "job__company")
        .prefetch_related(
            "student__student_skills__skill",
            "job__eligible_branches",
            "job__required_skills__skill",
        )
        .order_by("-applied_at")
    )

    search = request.GET.get("q", "").strip()

    if search:
        applications = applications.filter(
            Q(student__user__first_name__icontains=search)
            | Q(student__user__last_name__icontains=search)
            | Q(student__user__email__icontains=search)
            | Q(student__enrollment_number__icontains=search)
            | Q(job__title__icontains=search)
            | Q(job__company__name__icontains=search)
        )

    company_id = request.GET.get("company", "").strip()
    if company_id.isdecimal() and int(company_id) > 0:
        applications = applications.filter(
            job__company_id=int(company_id)
        )

    job_id = request.GET.get("job", "").strip()
    if job_id.isdecimal() and int(job_id) > 0:
        applications = applications.filter(job_id=int(job_id))

    status = request.GET.get("status", "").strip()
    if status in Application.Status.values:
        applications = applications.filter(status=status)

    branch = request.GET.get("branch", "").strip()
    valid_branches = dict(StudentProfile.BRANCH_CHOICES)

    if branch in valid_branches:
        applications = applications.filter(student__branch=branch)

    eligibility_status = request.GET.get("eligibility", "").strip()

    valid_eligibility_statuses = {
        "ELIGIBLE",
        "NOT_ELIGIBLE",
        "INCOMPLETE_PROFILE",
    }

    if eligibility_status in valid_eligibility_statuses:
        filtered_applications = []

        for application in applications.iterator(chunk_size=200):
            result = evaluate_eligibility(
                application.student,
                application.job,
            )

            if result["status"] == eligibility_status:
                filtered_applications.append(application)

        return filtered_applications

    return applications

def get_admin_filter_context(request):
    return {
        "companies": Company.objects.order_by("name"),
        "jobs": Job.objects.select_related("company").order_by("title"),
        "status_choices": Application.Status.choices,
        "branch_choices": StudentProfile.BRANCH_CHOICES,
        "selected_search": request.GET.get("q", ""),
        "selected_company": request.GET.get("company", ""),
        "selected_job": request.GET.get("job", ""),
        "selected_status": request.GET.get("status", ""),
        "selected_branch": request.GET.get("branch", ""),
        "selected_eligibility": request.GET.get("eligibility", ""),
    }


@login_required
@role_required(is_student)
@require_POST
def apply_for_job(request, job_id):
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
@role_required(is_student)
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


@login_required
@role_required(is_placement_admin)
def admin_application_list(request):
    applications = get_filtered_applications(request)

    paginator = Paginator(applications, 25)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "applications": page_obj.object_list,
        "page_obj": page_obj,
        "total_applications": paginator.count,
    }

    context.update(get_admin_filter_context(request))

    return render(
        request,
        "applications/admin_application_list.html",
        context,
    )


@login_required
@role_required(is_placement_admin)
def admin_applicant_detail(request, application_id):
    application = get_object_or_404(
        Application.objects
        .select_related("student__user", "job__company")
        .prefetch_related(
            "student__student_skills__skill",
            "status_history__changed_by",
            "job__eligible_branches",
            "job__required_skills__skill",
        ),
        pk=application_id,
    )

    student = application.student
    student_skills = student.student_skills.all()

    eligibility = evaluate_eligibility(
        student,
        application.job,
    )

    return render(
        request,
        "applications/applicant_detail.html",
        {
            "application": application,
            "student": student,
            "student_skills": student_skills,
            "eligibility": eligibility,
        },
    )

@login_required
@role_required(is_placement_admin)
def admin_download_applicant_resume(request, application_id):
    application = get_object_or_404(
        Application.objects.select_related("student__user"),
        pk=application_id,
    )

    resume = application.student.resume

    if not resume:
        raise Http404("Resume not found.")

    try:
        resume_file = resume.storage.open(resume.name, "rb")
    except FileNotFoundError:
        raise Http404("Resume file not found.")

    filename = Path(resume.name).name

    response = FileResponse(
        resume_file,
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )
    response["X-Content-Type-Options"] = "nosniff"

    return response

def safe_csv_value(value):
    value = str(value if value is not None else "")

    dangerous_prefix = value.lstrip(" \t\r\n\v\f\x00")

    if dangerous_prefix.startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


@login_required
@role_required(is_placement_admin)
def export_applications_csv(request):
    applications = get_filtered_applications(request)

    response = HttpResponse(
        content_type="text/csv; charset=utf-8"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="careerbridge_applicants_'
        f'{timezone.localdate()}.csv"'
    )

    response.write("\ufeff")

    writer = csv.writer(response)

    writer.writerow([
        "Student Name",
        "Email",
        "Enrollment Number",
        "Branch",
        "Graduation Year",
        "CGPA",
        "10th Percentage",
        "12th Percentage",
        "Phone",
        "Company",
        "Job Title",
        "Application Status",
        "Applied At",
        "Skills",
    ])

    for application in applications:
        student = application.student
        user = student.user

        skills = ", ".join(
            student_skill.skill.name
            for student_skill in student.student_skills.all()
        )

        applied_at = timezone.localtime(
            application.applied_at
        ).strftime("%d-%m-%Y %H:%M")

        writer.writerow([
            safe_csv_value(user.get_full_name()),
            safe_csv_value(user.email),
            safe_csv_value(student.enrollment_number),
            safe_csv_value(student.get_branch_display()),
            safe_csv_value(student.graduation_year),
            safe_csv_value(student.cgpa),
            safe_csv_value(student.tenth_percentage),
            safe_csv_value(student.twelfth_percentage),
            safe_csv_value(student.phone),
            safe_csv_value(application.job.company.name),
            safe_csv_value(application.job.title),
            safe_csv_value(application.get_status_display()),
            safe_csv_value(applied_at),
            safe_csv_value(skills),
        ])

    return response

@login_required
@role_required(is_placement_admin)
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
            try:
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

            except ValidationError as error:
                form.add_error(
                    "status",
                    "; ".join(error.messages),
                )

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
@role_required(is_student)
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
@role_required(is_student)
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        pk=notification_id,
        recipient=request.user,
    )

    notification.is_read = True
    notification.save(update_fields=["is_read"])

    messages.success(
        request,
        "Notification marked as read.",
    )

    return redirect("student_notifications")


@login_required
@role_required(is_student)
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(
        recipient=request.user,
        is_read=False,
    ).update(is_read=True)

    messages.success(
        request,
        "All notifications marked as read.",
    )

    return redirect("student_notifications")
