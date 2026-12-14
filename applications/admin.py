
from django.contrib import admin

from .models import Application,Notification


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


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "recipient",
        "application",
        "is_read",
        "created_at",
    )

    list_filter = ("is_read", "created_at")

    search_fields = (
        "recipient__email",
        "title",
        "message",
    )

    readonly_fields = ("created_at",)
