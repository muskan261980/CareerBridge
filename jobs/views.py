
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from .models import Job, EligibilityCriteria
from .forms import (
    JobForm,
    EligibilityCriteriaForm,
    JobEligibleBranchFormSet,
    JobRequiredSkillFormSet,
)


def is_placement_admin(user):
    return user.is_superuser or (
        user.is_authenticated and user.role == "ADMIN"
    )


admin_required = user_passes_test(is_placement_admin)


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
@admin_required
def job_list(request):
    jobs = Job.objects.select_related("company").all()
    return render(request, "jobs/job_list.html", {"jobs": jobs})


@login_required
@admin_required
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
@admin_required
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
@admin_required
def job_delete(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if request.method == "POST":
        job.delete()
        messages.success(request, "Job deleted successfully.")

    return redirect("job_list")
