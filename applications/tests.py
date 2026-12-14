
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse

from companies.models import Company
from students.models import StudentProfile, Skill, StudentSkill
from jobs.models import Job, EligibilityCriteria, JobEligibleBranch, JobRequiredSkill
from applications.models import Application


User = get_user_model()


class ApplicationTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            email="student@example.com",
            password="TestPassword123!",
        )

        self.profile = StudentProfile.objects.get(user=self.user)

        self.profile.branch = "CSE"
        self.profile.cgpa = 8.5
        self.profile.tenth_percentage = 85
        self.profile.twelfth_percentage = 80
        self.profile.save()

        self.company = Company.objects.create(
            name="Test Company",
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Python Developer",
            description="Backend development",
            status=Job.Status.OPEN,
        )

        EligibilityCriteria.objects.create(
            job=self.job,
            min_cgpa=7.5,
            min_tenth_percentage=60,
            min_twelfth_percentage=65,
        )

        JobEligibleBranch.objects.create(
            job=self.job,
            branch="CSE",
        )

        self.python = Skill.objects.create(
            name="Python",
            category="LANGUAGE",
        )

        JobRequiredSkill.objects.create(
            job=self.job,
            skill=self.python,
            is_mandatory=True,
        )

        StudentSkill.objects.create(
            student=self.profile,
            skill=self.python,
            proficiency="ADVANCED",
        )

        self.apply_url = reverse(
            "apply_for_job",
            args=[self.job.id],
        )

        self.client.login(
            email="student@example.com",
            password="TestPassword123!",
        )

    def test_eligible_student_can_apply(self):
        response = self.client.post(self.apply_url)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Application.objects.filter(
                student=self.profile,
                job=self.job,
            ).exists()
        )

    def test_student_cannot_apply_twice(self):
        self.client.post(self.apply_url)
        self.client.post(self.apply_url)

        self.assertEqual(
            Application.objects.filter(
                student=self.profile,
                job=self.job,
            ).count(),
            1,
        )

    def test_ineligible_student_cannot_apply(self):
        self.profile.cgpa = 6.0
        self.profile.save()

        self.client.post(self.apply_url)

        self.assertFalse(
            Application.objects.filter(
                student=self.profile,
                job=self.job,
            ).exists()
        )

    def test_incomplete_profile_cannot_apply(self):
        self.profile.cgpa = None
        self.profile.save()

        self.client.post(self.apply_url)

        self.assertFalse(
            Application.objects.filter(
                student=self.profile,
                job=self.job,
            ).exists()
        )

    def test_get_request_cannot_submit_application(self):
        response = self.client.get(self.apply_url)

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Application.objects.filter(
                student=self.profile,
                job=self.job,
            ).exists()
        )
