
from django.contrib import admin
from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "is_active", "created_at")
    search_fields = ("name", "location", "hr_email")
    list_filter = ("is_active",)

