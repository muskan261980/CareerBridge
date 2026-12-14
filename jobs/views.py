
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from students.models import StudentProfile
from jobs.services.eligibility import evaluate_eligibility
from applications.models import Application

from .models import Job, EligibilityCriteria
from .forms import (
    JobForm,
    EligibilityCriteriaForm,
    JobEligibleBranchFormSet,
    JobRequiredSkillFormSet,
)


def is_placement_admin(user):
    return (
        user.is_authenticated
        and (user.is_superuser or user.role == "ADMIN")
    )


def is_student(user):
    return user.is_authenticated and user.role == "STUDENT"


def role_required(test_func):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not test_func(request.user):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def render_job_form(
    request,
    job_form,
    criteria_form,
    branch_formset,
    skill_formset,
    page_title,
):
    return render(
        request,
        "jobs/job_form.html",
        {
            "job_form": job_form,
            "criteria_form": criteria_form,
            "branch_formset": branch_formset,
            "skill_formset": skill_formset,
            "page_title": page_title,
        },
    )


@login_required
@role_required(is_placement_admin)
def job_list(request):
    jobs = Job.objects.select_related("company").all()

    return render(
        request,
        "jobs/job_list.html",
        {"jobs": jobs},
    )


@login_required
@role_required(is_placement_admin)
def job_create(request):
    job = Job()

    job_form = JobForm(request.POST or None)
    criteria_form = EligibilityCriteriaForm(request.POST or None)

    branch_formset = JobEligibleBranchFormSet(
        request.POST or None,
        instance=job,
        prefix="branches",
    )

    skill_formset = JobRequiredSkillFormSet(
        request.POST or None,
        instance=job,
        prefix="skills",
    )

    if request.method == "POST":
        if (
            job_form.is_valid()
            and criteria_form.is_valid()
            and branch_formset.is_valid()
            and skill_formset.is_valid()
        ):
            with transaction.atomic():
                job = job_form.save(commit=False)
                job.posted_by = request.user
                job.save()

                criteria = criteria_form.save(commit=False)
                criteria.job = job
                criteria.save()

                branch_formset.instance = job
                branch_formset.save()

                skill_formset.instance = job
                skill_formset.save()

            messages.success(request, "Job posted successfully.")
            return redirect("job_list")

    return render_job_form(
        request,
        job_form,
        criteria_form,
        branch_formset,
        skill_formset,
        "Create Job",
    )


@login_required
@role_required(is_placement_admin)
def job_edit(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    criteria = getattr(job, "eligibility", None)

    if criteria is None:
        criteria = EligibilityCriteria(job=job)

    job_form = JobForm(request.POST or None, instance=job)

    criteria_form = EligibilityCriteriaForm(
        request.POST or None,
        instance=criteria,
    )

    branch_formset = JobEligibleBranchFormSet(
        request.POST or None,
        instance=job,
        prefix="branches",
    )

    skill_formset = JobRequiredSkillFormSet(
        request.POST or None,
        instance=job,
        prefix="skills",
    )

    if request.method == "POST":
        if (
            job_form.is_valid()
            and criteria_form.is_valid()
            and branch_formset.is_valid()
            and skill_formset.is_valid()
        ):
            with transaction.atomic():
                job_form.save()
                criteria_form.save()
                branch_formset.save()
                skill_formset.save()

            messages.success(request, "Job updated successfully.")
            return redirect("job_list")

    return render_job_form(
        request,
        job_form,
        criteria_form,
        branch_formset,
        skill_formset,
        "Edit Job",
    )


@login_required
@role_required(is_placement_admin)
@require_POST
def job_delete(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    try:
        job.delete()
        messages.success(request, "Job deleted successfully.")
    except ProtectedError:
        messages.error(
            request,
            "This job has applications and cannot be deleted.",
        )

    return redirect("job_list")


@login_required
@role_required(is_student)
def student_job_list(request):
    today = timezone.localdate()

    jobs = (
        Job.objects
        .filter(
            status=Job.Status.OPEN,
            company__is_active=True,
        )
        .filter(
            Q(application_deadline__isnull=True)
            | Q(application_deadline__gte=today)
        )
        .select_related("company")
        .prefetch_related(
            "eligible_branches",
            "required_skills__skill",
        )
    )

    search = request.GET.get("search", "").strip()
    location = request.GET.get("location", "").strip()

    if search:
        jobs = jobs.filter(
            Q(title__icontains=search)
            | Q(company__name__icontains=search)
            | Q(description__icontains=search)
        )

    if location:
        jobs = jobs.filter(location__icontains=location)

    return render(
        request,
        "jobs/student_job_list.html",
        {
            "jobs": jobs,
            "search": search,
            "location": location,
        },
    )


@login_required
@role_required(is_student)
def student_job_detail(request, job_id):
    today = timezone.localdate()

    job = get_object_or_404(
        Job.objects
        .select_related("company")
        .prefetch_related(
            "eligible_branches",
            "required_skills__skill",
        ),
        id=job_id,
        status=Job.Status.OPEN,
        company__is_active=True,
    )

    if job.application_deadline and job.application_deadline < today:
        messages.info(
            request,
            "This job's application deadline has passed.",
        )
        return redirect("student_job_list")

    criteria = getattr(job, "eligibility", None)

    student_profile = get_object_or_404(
        StudentProfile,
        user=request.user,
    )

    eligibility_result = evaluate_eligibility(
        student_profile,
        job,
    )

    existing_application = Application.objects.filter(
        student=student_profile,
        job=job,
    ).first()

    return render(
        request,
        "jobs/student_job_detail.html",
        {
            "job": job,
            "criteria": criteria,
            "eligibility_result": eligibility_result,
            "existing_application": existing_application,
        },
    )
