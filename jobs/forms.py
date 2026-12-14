from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone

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
            "description": forms.Textarea(
                attrs={"rows": 5}
            ),
            "application_deadline": forms.DateInput(
                attrs={"type": "date"}
            ),
        }

    def clean_title(self):
        title = self.cleaned_data.get("title", "").strip()

        if not title:
            raise forms.ValidationError(
                "Job title is required."
            )

        return title

    def clean_description(self):
        description = self.cleaned_data.get("description", "").strip()

        if not description:
            raise forms.ValidationError(
                "Job description is required."
            )

        return description

    def clean_location(self):
        return self.cleaned_data.get("location", "").strip()

    def clean(self):
        cleaned_data = super().clean()

        status = cleaned_data.get("status")
        deadline = cleaned_data.get("application_deadline")

        if (
            status == Job.Status.OPEN
            and deadline is not None
            and deadline < timezone.localdate()
        ):
            self.add_error(
                "application_deadline",
                "An open job cannot have a past application deadline."
            )

        return cleaned_data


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