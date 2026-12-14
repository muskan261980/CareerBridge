
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Avg, Count, Max, Q
from django.shortcuts import render

from companies.models import Company
from jobs.models import Job
from students.models import StudentProfile
from applications.models import Application


User = get_user_model()


def is_placement_admin(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.role == "ADMIN"
        )
    )


@login_required
@user_passes_test(is_placement_admin)
def placement_dashboard(request):

    total_students = User.objects.filter(
        role="STUDENT"
    ).count()

    total_companies = Company.objects.filter(
        is_active=True
    ).count()

    total_jobs = Job.objects.filter(
        status=Job.Status.OPEN,
        company__is_active=True,
    ).count()

    application_stats = Application.objects.aggregate(
        total_applications=Count("id"),

        selected_count=Count(
            "id",
            filter=Q(status=Application.Status.SELECTED),
        ),

        selected_students=Count(
            "student_id",
            filter=Q(status=Application.Status.SELECTED),
            distinct=True,
        ),

        average_package=Avg(
            "job__package_lpa",
            filter=Q(
                status=Application.Status.SELECTED,
                job__package_lpa__isnull=False,
            ),
        ),

        highest_package=Max(
            "job__package_lpa",
            filter=Q(
                status=Application.Status.SELECTED,
                job__package_lpa__isnull=False,
            ),
        ),
    )

    total_applications = application_stats["total_applications"]
    selected_count = application_stats["selected_count"]
    selected_students = application_stats["selected_students"]

    placement_rate = (
        round((selected_students / total_students) * 100, 2)
        if total_students else 0
    )

    status_counts = dict(
        Application.objects
        .order_by()
        .values("status")
        .annotate(total=Count("id"))
        .values_list("status", "total")
    )

    status_chart_data = [
        {
            "label": label,
            "count": status_counts.get(value, 0),
        }
        for value, label in Application.Status.choices
    ]

    branch_data = (
        StudentProfile.objects
        .filter(applications__status=Application.Status.SELECTED)
        .values("branch")
        .annotate(
            selected_students=Count("user_id", distinct=True)
        )
        .order_by("-selected_students")
    )

    branch_labels = dict(
        StudentProfile._meta.get_field("branch").choices
    )

    branch_chart_data = [
        {
            "label": branch_labels.get(
                item["branch"],
                item["branch"] or "Unknown",
            ),
            "count": item["selected_students"],
        }
        for item in branch_data
    ]

    company_data = (
        Company.objects
        .filter(is_active=True)
        .annotate(
            selected_count=Count(
                "jobs__applications",
                filter=Q(
                    jobs__applications__status=Application.Status.SELECTED
                ),
                distinct=True,
            ),
        )
        .order_by("-selected_count", "name")[:10]
    )

    company_chart_data = [
        {
            "label": item.name,
            "count": item.selected_count,
        }
        for item in company_data
    ]

    context = {
        "total_students": total_students,
        "total_companies": total_companies,
        "total_jobs": total_jobs,
        "total_applications": total_applications,
        "selected_count": selected_count,
        "selected_students": selected_students,
        "placement_rate": placement_rate,
        "average_package": application_stats["average_package"],
        "highest_package": application_stats["highest_package"],
        "status_chart_data": status_chart_data,
        "branch_chart_data": branch_chart_data,
        "company_chart_data": company_chart_data,
    }

    return render(
        request,
        "placement_analytics/placement_dashboard.html",
        context,
    )
