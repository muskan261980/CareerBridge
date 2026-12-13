
from django import forms
from .models import StudentProfile, StudentSkill


class StudentProfileForm(forms.ModelForm):

    class Meta:
        model = StudentProfile
        fields = [
            "enrollment_number",
            "branch",
            "graduation_year",
            "cgpa",
            "tenth_percentage",
            "twelfth_percentage",
            "phone",
        ]

        widgets = {
            "enrollment_number": forms.TextInput(attrs={"class": "form-control"}),
            "branch": forms.Select(attrs={"class": "form-select"}),
            "graduation_year": forms.NumberInput(attrs={"class": "form-control"}),
            "cgpa": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "tenth_percentage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "twelfth_percentage": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
        }


class StudentSkillForm(forms.ModelForm):

    class Meta:
        model = StudentSkill
        fields = ["skill", "proficiency"]

        widgets = {
            "skill": forms.Select(attrs={"class": "form-select"}),
            "proficiency": forms.Select(attrs={"class": "form-select"}),
        }
