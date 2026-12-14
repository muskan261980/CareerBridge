import re

from django import forms

from .models import Company


class CompanyForm(forms.ModelForm):

    class Meta:
        model = Company
        fields = [
            "name",
            "website",
            "description",
            "location",
            "hr_email",
            "hr_contact",
            "is_active",
        ]

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data.get("name", "").strip()

        if not name:
            raise forms.ValidationError(
                "Company name is required."
            )

        duplicate = Company.objects.filter(name__iexact=name)

        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)

        if duplicate.exists():
            raise forms.ValidationError(
                "A company with this name already exists."
            )

        return name

    def clean_location(self):
        return self.cleaned_data.get("location", "").strip()

    def clean_hr_email(self):
        return self.cleaned_data.get("hr_email", "").strip().lower()

    def clean_hr_contact(self):
        contact = self.cleaned_data.get("hr_contact", "").strip()

        if not contact:
            return contact

        if not re.fullmatch(r"\+?[0-9][0-9\s().-]*", contact):
            raise forms.ValidationError(
                "Enter a valid HR contact number."
            )

        digit_count = sum(character.isdigit() for character in contact)

        if not 7 <= digit_count <= 15:
            raise forms.ValidationError(
                "HR contact must contain between 7 and 15 digits."
            )

        return contact

    def clean_description(self):
        return self.cleaned_data.get("description", "").strip()