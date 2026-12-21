
from collections import defaultdict
from functools import wraps

from django.shortcuts import render, redirect
from django.contrib.auth import login, get_user_model
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy
from django.db import models
from django.utils import timezone

from .forms import StudentRegistrationForm

from applications.models import Application, Notification
from companies.models import Company
from jobs.models import Job
from jobs.services.eligibility import evaluate_eligibility
from students.models import StudentProfile


def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


def is_placement_admin(user):
    return user.is_authenticated and user.role == "ADMIN"


def role_required(test_func):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not test_func(request.user):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    return redirect("login")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend",
            )
            return redirect("dashboard")
    else:
        form = StudentRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


class RoleBasedLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        if is_placement_admin(self.request.user):
            return reverse_lazy("admin_dashboard")

        if is_student(self.request.user):
            return reverse_lazy("student_dashboard")

        raise PermissionDenied


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("login")


@login_required
def dashboard(request):
    if is_placement_admin(request.user):
        return redirect("admin_dashboard")

    if is_student(request.user):
        return redirect("student_dashboard")

    raise PermissionDenied


@login_required
@role_required(is_student)
def student_dashboard(request):
    student_profile = StudentProfile.objects.filter(
        user=request.user
    ).first()

    applications = Application.objects.none()
    total_applications = 0
    selected_applications = 0
    recent_applications = []
    eligible_jobs_count = 0
    profile_completion = 0

    if student_profile:
        applications = (
            Application.objects
            .filter(student=student_profile)
            .select_related("job__company")
        )

        total_applications = applications.count()

        selected_applications = applications.filter(
            status=Application.Status.SELECTED
        ).count()

        recent_applications = applications[:5]

        profile_fields = [
            student_profile.enrollment_number,
            student_profile.branch,
            student_profile.graduation_year,
            student_profile.cgpa,
            student_profile.tenth_percentage,
            student_profile.twelfth_percentage,
            student_profile.phone,
        ]

        completed_fields = sum(
            1 for value in profile_fields if value
        )

        has_skills = student_profile.student_skills.exists()

        if has_skills:
            completed_fields += 1

        profile_completion = round(
            (completed_fields / 8) * 100
        )

        today = timezone.localdate()

        available_jobs = (
            Job.objects
            .filter(
                status=Job.Status.OPEN,
                company__is_active=True,
            )
            .filter(
                models.Q(application_deadline__isnull=True)
                | models.Q(application_deadline__gte=today)
            )
            .select_related("company", "eligibility")
            .prefetch_related(
                "eligible_branches",
                "required_skills__skill",
            )
        )

        eligible_jobs_count = sum(
            1
            for job in available_jobs
            if evaluate_eligibility(
                student_profile,
                job,
            )["is_eligible"]
        )

    unread_notifications = Notification.objects.filter(
        recipient=request.user,
        is_read=False,
    ).count()

    context = {
        "total_applications": total_applications,
        "selected_applications": selected_applications,
        "unread_notifications": unread_notifications,
        "eligible_jobs_count": eligible_jobs_count,
        "profile_completion": profile_completion,
        "recent_applications": recent_applications,
    }

    return render(
        request,
        "accounts/student_dashboard.html",
        context,
    )


@login_required
@role_required(is_placement_admin)
def admin_dashboard(request):
    User = get_user_model()

    total_students = User.objects.filter(
        role="STUDENT"
    ).count()

    total_companies = Company.objects.filter(
        is_active=True
    ).count()

    open_jobs = Job.objects.filter(
        status=Job.Status.OPEN,
        company__is_active=True,
    ).count()

    total_applications = Application.objects.count()

    selected_students = (
        Application.objects
        .filter(status=Application.Status.SELECTED)
        .values("student_id")
        .distinct()
        .count()
    )

    recent_applications = (
        Application.objects
        .select_related(
            "student__user",
            "job__company",
        )
        .order_by("-applied_at")[:6]
    )

    recent_companies = Company.objects.order_by(
        "-created_at"
    )[:5]

    recent_jobs = (
        Job.objects
        .select_related("company")
        .order_by("-created_at")[:5]
    )

    eligibility_counts = {
        "ELIGIBLE": 0,
        "NOT_ELIGIBLE": 0,
        "INCOMPLETE_PROFILE": 0,
    }

    company_stats = {}
    job_stats = {}

    applications_for_eligibility = (
        Application.objects
        .select_related(
            "student",
            "job",
            "job__company",
        )
        .prefetch_related(
            "student__student_skills__skill",
            "job__eligible_branches",
            "job__required_skills__skill",
        )
        .order_by()
    )

    for application in applications_for_eligibility:
        result = evaluate_eligibility(
            application.student,
            application.job,
        )

        eligibility_status = result["status"]

        if eligibility_status not in eligibility_counts:
            continue

        eligibility_counts[eligibility_status] += 1

        company_id = application.job.company_id
        job_id = application.job_id

        if company_id not in company_stats:
            company_stats[company_id] = {
                "name": application.job.company.name,
                "total": 0,
                "eligible": 0,
                "not_eligible": 0,
                "incomplete": 0,
            }

        if job_id not in job_stats:
            job_stats[job_id] = {
                "name": application.job.title,
                "company": application.job.company.name,
                "total": 0,
                "eligible": 0,
                "not_eligible": 0,
                "incomplete": 0,
            }

        company_stats[company_id]["total"] += 1
        job_stats[job_id]["total"] += 1

        if eligibility_status == "ELIGIBLE":
            company_stats[company_id]["eligible"] += 1
            job_stats[job_id]["eligible"] += 1

        elif eligibility_status == "NOT_ELIGIBLE":
            company_stats[company_id]["not_eligible"] += 1
            job_stats[job_id]["not_eligible"] += 1

        elif eligibility_status == "INCOMPLETE_PROFILE":
            company_stats[company_id]["incomplete"] += 1
            job_stats[job_id]["incomplete"] += 1

    eligible_applications = eligibility_counts["ELIGIBLE"]
    not_eligible_applications = eligibility_counts["NOT_ELIGIBLE"]
    incomplete_applications = eligibility_counts["INCOMPLETE_PROFILE"]

    evaluated_applications = sum(eligibility_counts.values())

    if evaluated_applications:
        eligible_percentage = round(
            eligible_applications / evaluated_applications * 100
        )
        not_eligible_percentage = round(
            not_eligible_applications / evaluated_applications * 100
        )
        incomplete_percentage = round(
            incomplete_applications / evaluated_applications * 100
        )
    else:
        eligible_percentage = 0
        not_eligible_percentage = 0
        incomplete_percentage = 0

    def prepare_breakdown(stats):
        rows = []

        for item in stats.values():
            total = item["total"]

            item["eligible_percentage"] = round(
                item["eligible"] / total * 100
            ) if total else 0

            rows.append(item)

        return sorted(
            rows,
            key=lambda item: (
                item["total"],
                item["eligible"],
            ),
            reverse=True,
        )[:5]

    eligibility_by_company = prepare_breakdown(company_stats)
    eligibility_by_job = prepare_breakdown(job_stats)

    context = {
        "total_students": total_students,
        "total_companies": total_companies,
        "open_jobs": open_jobs,
        "total_applications": total_applications,
        "selected_students": selected_students,
        "recent_applications": recent_applications,
        "recent_companies": recent_companies,
        "recent_jobs": recent_jobs,

        "eligible_applications": eligible_applications,
        "not_eligible_applications": not_eligible_applications,
        "incomplete_applications": incomplete_applications,
        "evaluated_applications": evaluated_applications,

        "eligible_percentage": eligible_percentage,
        "not_eligible_percentage": not_eligible_percentage,
        "incomplete_percentage": incomplete_percentage,

        "eligibility_by_company": eligibility_by_company,
        "eligibility_by_job": eligibility_by_job,
    }

    return render(
        request,
        "accounts/admin_dashboard.html",
        context,
    )
