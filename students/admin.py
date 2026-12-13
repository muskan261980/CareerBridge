
from django.contrib import admin
from .models import StudentProfile, Skill, StudentSkill


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "enrollment_number",
        "branch",
        "cgpa",
        "graduation_year"
    )
    search_fields = ("user__email", "enrollment_number")
    list_filter = ("branch", "graduation_year")


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category")
    search_fields = ("name",)
    list_filter = ("category",)


@admin.register(StudentSkill)
class StudentSkillAdmin(admin.ModelAdmin):
    list_display = ("student", "skill", "proficiency")
    list_filter = ("proficiency", "skill__category")
