
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model

from companies.models import Company
from students.models import StudentProfile, Skill, StudentSkill
from jobs.models import (
    Job,
    EligibilityCriteria,
    JobEligibleBranch,
    JobRequiredSkill,
)
from jobs.services.eligibility import evaluate_eligibility
from django.urls import reverse

User = get_user_model()


class EligibilityEngineTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="student@example.com",
            password="TestPassword123!",
        )

        self.profile = StudentProfile.objects.get(user=self.user)
        self.profile.branch = "CSE"
        self.profile.cgpa = Decimal("8.50")
        self.profile.tenth_percentage = Decimal("85.00")
        self.profile.twelfth_percentage = Decimal("80.00")
        self.profile.save()

        self.company = Company.objects.create(
            name="Test Company",
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Python Developer",
            description="Backend development role",
        )

        self.criteria = EligibilityCriteria.objects.create(
            job=self.job,
            min_cgpa=Decimal("7.50"),
            min_tenth_percentage=Decimal("60.00"),
            min_twelfth_percentage=Decimal("65.00"),
        )

        self.python = Skill.objects.create(
            name="Python",
            category="LANGUAGE",
        )

        self.django = Skill.objects.create(
            name="Django",
            category="FRAMEWORK",
        )

        JobEligibleBranch.objects.create(
            job=self.job,
            branch="CSE",
        )

        JobRequiredSkill.objects.create(
            job=self.job,
            skill=self.python,
            is_mandatory=True,
        )

        JobRequiredSkill.objects.create(
            job=self.job,
            skill=self.django,
            is_mandatory=False,
        )

        StudentSkill.objects.create(
            student=self.profile,
            skill=self.python,
            proficiency="ADVANCED",
        )

    def test_eligible_student(self):
        result = evaluate_eligibility(self.profile, self.job)

        self.assertEqual(result["status"], "ELIGIBLE")
        self.assertTrue(result["is_eligible"])
        self.assertEqual(
            result["missing_optional_skills"],
            ["Django"],
        )

    def test_student_fails_academic_criteria(self):
        self.profile.cgpa = Decimal("6.50")
        self.profile.save()

        result = evaluate_eligibility(self.profile, self.job)

        self.assertEqual(result["status"], "NOT_ELIGIBLE")
        self.assertIn("CGPA", result["failures"])

    def test_student_missing_academic_information(self):
        self.profile.cgpa = None
        self.profile.save()

        result = evaluate_eligibility(self.profile, self.job)

        self.assertEqual(result["status"], "INCOMPLETE_PROFILE")
        self.assertIn("CGPA", result["incomplete_fields"])

    def test_student_fails_branch_requirement(self):
        self.profile.branch = "ME"
        self.profile.save()

        result = evaluate_eligibility(self.profile, self.job)

        self.assertEqual(result["status"], "NOT_ELIGIBLE")
        self.assertIn("Branch", result["failures"])

    def test_student_missing_mandatory_skill(self):
        StudentSkill.objects.filter(
            student=self.profile,
            skill=self.python,
        ).delete()
        StudentSkill.objects.create(
        student=self.profile,
        skill=self.django,
        proficiency="INTERMEDIATE",
    )

        result = evaluate_eligibility(self.profile, self.job)

        self.assertEqual(result["status"], "NOT_ELIGIBLE")
        self.assertIn(
            "Python",
            result["missing_mandatory_skills"],
        )

class JobSecurityTests(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            email="jobstudent@example.com",
            password="StrongPass!9284",
        )

        self.admin = User.objects.create_user(
            email="jobadmin@example.com",
            password="StrongPass!9284",
            role="ADMIN",
        )

        self.company = Company.objects.create(
            name="Job Security Company",
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Backend Developer",
            description="Python backend development",
            status=Job.Status.OPEN,
        )

    def test_anonymous_user_cannot_access_admin_job_list(self):
        response = self.client.get(
            reverse("job_list")
        )

        self.assertEqual(response.status_code, 302)

    def test_student_cannot_access_admin_job_list(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("job_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_admin_job_list(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("job_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_student_cannot_create_job(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("job_create")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_cannot_access_student_job_list(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("student_job_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_student_can_access_student_job_list(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("student_job_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_job_delete_rejects_get_request(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                "job_delete",
                args=[self.job.id],
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            Job.objects.filter(
                id=self.job.id
            ).exists()
        )