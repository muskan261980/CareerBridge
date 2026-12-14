
from django.db import transaction

from .models import (
    Application,
    ApplicationStatusHistory,
    Notification,
)


@transaction.atomic
def update_application_status(
    application,
    new_status,
    changed_by,
    remarks="",
):
    valid_statuses = Application.Status.values

    if new_status not in valid_statuses:
        raise ValueError("Invalid application status.")

    previous_status = application.status

    if previous_status == new_status:
        if application.remarks != remarks:
            application.remarks = remarks
            application.save(
                update_fields=["remarks", "updated_at"]
            )
        return None

    application.status = new_status
    application.remarks = remarks

    application.save(
        update_fields=["status", "remarks", "updated_at"]
    )

    history = ApplicationStatusHistory.objects.create(
        application=application,
        previous_status=previous_status,
        new_status=new_status,
        changed_by=changed_by,
        remarks=remarks,
    )

    status_display = application.get_status_display()

    Notification.objects.create(
        recipient=application.student.user,
        application=application,
        title="Application Status Updated",
        message=(
            f"Your application for {application.job.title} "
            f"at {application.job.company.name} "
            f"is now {status_display}."
        ),
    )

    return history
