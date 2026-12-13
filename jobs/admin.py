
from django.contrib import admin
from .models import (
    Job,
    EligibilityCriteria,
    JobEligibleBranch,
    JobRequiredSkill,
)


class JobEligibleBranchInline(admin.TabularInline):
    model = JobEligibleBranch
    extra = 1


class JobRequiredSkillInline(admin.TabularInline):
    model = JobRequiredSkill
    extra = 1


class EligibilityCriteriaInline(admin.StackedInline):
    model = EligibilityCriteria
    extra = 0
    max_num = 1


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "employment_type",
        "status",
        "application_deadline",
    )
    search_fields = ("title", "company__name")
    list_filter = ("status", "employment_type", "company")
    inlines = [
        EligibilityCriteriaInline,
        JobEligibleBranchInline,
        JobRequiredSkillInline,
    ]


admin.site.register(EligibilityCriteria)
admin.site.register(JobEligibleBranch)
admin.site.register(JobRequiredSkill)
