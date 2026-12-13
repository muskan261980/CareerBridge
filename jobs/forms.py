
from django import forms
from django.forms import inlineformset_factory

from .models import (
    Job,
    EligibilityCriteria,
    JobEligibleBranch,
    JobRequiredSkill,
)


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "company",
            "title",
            "description",
            "location",
            "employment_type",
            "package_lpa",
            "application_deadline",
            "status",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "application_deadline": forms.DateInput(
                attrs={"type": "date"}
            ),
        }


class EligibilityCriteriaForm(forms.ModelForm):
    class Meta:
        model = EligibilityCriteria
        fields = [
            "min_cgpa",
            "min_tenth_percentage",
            "min_twelfth_percentage",
        ]


class JobEligibleBranchForm(forms.ModelForm):
    class Meta:
        model = JobEligibleBranch
        fields = ["branch"]


class JobRequiredSkillForm(forms.ModelForm):
    class Meta:
        model = JobRequiredSkill
        fields = ["skill", "is_mandatory"]


JobEligibleBranchFormSet = inlineformset_factory(
    Job,
    JobEligibleBranch,
    form=JobEligibleBranchForm,
    extra=1,
    can_delete=True,
)

JobRequiredSkillFormSet = inlineformset_factory(
    Job,
    JobRequiredSkill,
    form=JobRequiredSkillForm,
    extra=1,
    can_delete=True,
)
