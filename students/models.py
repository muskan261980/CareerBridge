
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class StudentProfile(models.Model):

    BRANCH_CHOICES = [
        ("CSE", "Computer Science"),
        ("AIML", "Artificial Intelligence and ML"),
        ("IT", "Information Technology"),
        ("ECE", "Electronics and Communication"),
        ("ME", "Mechanical Engineering"),
        ("CIVIL", "Civil Engineering"),
        ("OTHER", "Other"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )

    enrollment_number = models.CharField(
        max_length=30,
        unique=True,
        null=True,
        blank=True
    )

    branch = models.CharField(
        max_length=20,
        choices=BRANCH_CHOICES,
        blank=True
    )

    graduation_year = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(10)
        ],
        null=True,
        blank=True
    )

    tenth_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ],
        null=True,
        blank=True
    )

    twelfth_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ],
        null=True,
        blank=True
    )

    phone = models.CharField(max_length=15, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - {self.enrollment_number or 'Profile Incomplete'}"


class Skill(models.Model):

    CATEGORY_CHOICES = [
        ("LANGUAGE", "Programming Language"),
        ("FRAMEWORK", "Framework"),
        ("DATABASE", "Database"),
        ("TOOL", "Development Tool"),
        ("OTHER", "Other"),
    ]

    name = models.CharField(max_length=100, unique=True)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="OTHER"
    )

    def __str__(self):
        return self.name


class StudentSkill(models.Model):

    PROFICIENCY_CHOICES = [
        ("BEGINNER", "Beginner"),
        ("INTERMEDIATE", "Intermediate"),
        ("ADVANCED", "Advanced"),
    ]

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="student_skills"
    )

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="student_skills"
    )

    proficiency = models.CharField(
        max_length=20,
        choices=PROFICIENCY_CHOICES,
        default="BEGINNER"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "skill"],
                name="unique_student_skill"
            )
        ]

    def __str__(self):
        return f"{self.student.user.email} - {self.skill.name}"
