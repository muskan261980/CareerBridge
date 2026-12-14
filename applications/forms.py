from django import forms

from .models import Application
from .services import get_allowed_status_transitions


class ApplicationStatusForm(forms.ModelForm):

    class Meta:
        model = Application
        fields = ["status", "remarks"]

        widgets = {
            "status": forms.Select(
                attrs={"class": "form-select"}
            ),
            "remarks": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Enter remarks for the student",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            current_status = self.instance.status

            allowed_statuses = get_allowed_status_transitions(
                current_status
            )

            available_statuses = {
                value: label
                for value, label in Application.Status.choices
                if value == current_status or value in allowed_statuses
            }

            self.fields["status"].choices = [
                (value, label)
                for value, label in Application.Status.choices
                if value in available_statuses
            ]

    def clean_remarks(self):
        return self.cleaned_data.get("remarks", "").strip()