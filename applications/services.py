from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    Application,
    ApplicationStatusHistory,
    Notification,
)


ALLOWED_STATUS_TRANSITIONS = {
    Application.Status.APPLIED: {
        Application.Status.UNDER_REVIEW,
    },
    Application.Status.UNDER_REVIEW: {
        Application.Status.SHORTLISTED,
        Application.Status.REJECTED,
    },
    Application.Status.SHORTLISTED: {
        Application.Status.SELECTED,
        Application.Status.REJECTED,
    },
    Application.Status.SELECTED: set(),
    Application.Status.REJECTED: set(),
}


def get_allowed_status_transitions(current_status):
    return ALLOWED_STATUS_TRANSITIONS.get(current_status, set())


@transaction.atomic
def update_application_status(
    application,
    new_status,
    changed_by,
    remarks="",
):
    if not application.pk:
        raise ValidationError(
            "Cannot update an unsaved application."
        )

    valid_statuses = Application.Status.values

    if new_status not in valid_statuses:
        raise ValidationError(
            "Invalid application status."
        )

    locked_application = (
        Application.objects
        .select_for_update()
        .select_related(
            "student__user",
            "job__company",
        )
        .get(pk=application.pk)
    )

    remarks = (remarks or "").strip()
    previous_status = locked_application.status

    if previous_status == new_status:
        if locked_application.remarks != remarks:
            locked_application.remarks = remarks
            locked_application.save(
                update_fields=["remarks", "updated_at"]
            )

        return None

    allowed_transitions = get_allowed_status_transitions(
        previous_status
    )

    if new_status not in allowed_transitions:
        raise ValidationError(
            f"Cannot change application status from "
            f"{locked_application.get_status_display()} to "
            f"{dict(Application.Status.choices).get(new_status, new_status)}."
        )

    locked_application.status = new_status
    locked_application.remarks = remarks

    locked_application.save(
        update_fields=[
            "status",
            "remarks",
            "updated_at",
        ]
    )

    history = ApplicationStatusHistory.objects.create(
        application=locked_application,
        previous_status=previous_status,
        new_status=new_status,
        changed_by=changed_by,
        remarks=remarks,
    )

    status_display = locked_application.get_status_display()

    Notification.objects.create(
        recipient=locked_application.student.user,
        application=locked_application,
        title="Application Status Updated",
        message=(
            f"Your application for "
            f"{locked_application.job.title} "
            f"at {locked_application.job.company.name} "
            f"is now {status_display}."
        ),
    )

    return history