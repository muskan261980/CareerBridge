
import re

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
            "profile_photo",
            "resume",
        ]

        widgets = {
            "enrollment_number": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "branch": forms.Select(
                attrs={"class": "form-select"}
            ),
            "graduation_year": forms.NumberInput(
                attrs={"class": "form-control"}
            ),
            "cgpa": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01"}
            ),
            "tenth_percentage": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01"}
            ),
            "twelfth_percentage": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "profile_photo": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/jpeg,image/png,image/webp"
                }
            ),
            "resume": forms.FileInput(
                attrs={
                    "class": "form-control",
                    "accept": "application/pdf"
                }
            ),
        }

    def clean_enrollment_number(self):
        enrollment_number = self.cleaned_data.get("enrollment_number")

        if not enrollment_number:
            return enrollment_number

        enrollment_number = enrollment_number.strip()

        if not enrollment_number:
            return None

        duplicate = StudentProfile.objects.filter(
            enrollment_number__iexact=enrollment_number
        )

        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)

        if duplicate.exists():
            raise forms.ValidationError(
                "This enrollment number is already registered."
            )

        return enrollment_number

    def clean_graduation_year(self):
        year = self.cleaned_data.get("graduation_year")

        if year is not None and year <= 0:
            raise forms.ValidationError(
                "Enter a valid graduation year."
            )

        return year

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()

        if not phone:
            return phone

        if not re.fullmatch(r"\+?[0-9][0-9\s().-]*", phone):
            raise forms.ValidationError(
                "Enter a valid phone number."
            )

        digit_count = sum(character.isdigit() for character in phone)

        if not 7 <= digit_count <= 15:
            raise forms.ValidationError(
                "Phone number must contain between 7 and 15 digits."
            )

        return phone


class StudentSkillForm(forms.ModelForm):

    class Meta:
        model = StudentSkill
        fields = ["skill", "proficiency"]

        widgets = {
            "skill": forms.Select(
                attrs={"class": "form-select"}
            ),
            "proficiency": forms.Select(
                attrs={"class": "form-select"}
            ),
        }
