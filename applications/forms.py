
from django import forms

from .models import Application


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
