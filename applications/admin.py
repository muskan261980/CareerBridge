
from django.contrib import admin

from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "job",
        "status",
        "applied_at",
        "updated_at",
    )

    list_filter = (
        "status",
        "applied_at",
    )

    search_fields = (
        "student__user__email",
        "job__title",
        "job__company__name",
    )

    readonly_fields = (
        "applied_at",
        "updated_at",
    )

    list_editable = ("status",)

    ordering = ("-applied_at",)
