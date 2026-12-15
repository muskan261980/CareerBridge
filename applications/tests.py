
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse

from companies.models import Company
from students.models import StudentProfile, Skill, StudentSkill
from jobs.models import Job, EligibilityCriteria, JobEligibleBranch, JobRequiredSkill
from applications.models import Application
from applications.models import Notification
from io import BytesIO
from unittest.mock import patch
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

        self.assertEqual(response.status_code, 405)

        self.assertFalse(
            Application.objects.filter(
                student=self.profile,
                job=self.job,
            ).exists()
        )

class ApplicationSecurityTests(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            email="student1@example.com",
            password="StrongPass!9284",
        )

        self.other_student = User.objects.create_user(
            email="student2@example.com",
            password="StrongPass!9284",
        )

        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="StrongPass!9284",
            role="ADMIN",
        )

        self.company = Company.objects.create(
            name="Security Test Company",
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Security Test Developer",
            description="Testing application security",
            status=Job.Status.OPEN,
        )

        self.profile = StudentProfile.objects.get(
            user=self.student
        )

        self.application = Application.objects.create(
            student=self.profile,
            job=self.job,
        )

        self.notification = Notification.objects.create(
            recipient=self.student,
            application=self.application,
            title="Application Update",
            message="Your application status has changed.",
        )

    def test_anonymous_user_cannot_access_admin_applications(self):
        response = self.client.get(
            reverse("admin_application_list")
        )

        self.assertEqual(response.status_code, 302)

    def test_student_cannot_access_admin_applications(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("admin_application_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_admin_applications(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("admin_application_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_student_cannot_access_another_students_notification(self):
        self.client.force_login(self.other_student)

        response = self.client.post(
            reverse(
                "mark_notification_read",
                args=[self.notification.id],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

    def test_notification_read_rejects_get_request(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse(
                "mark_notification_read",
                args=[self.notification.id],
            )
        )

        self.assertEqual(response.status_code, 405)

    def test_student_can_mark_own_notification_as_read(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse(
                "mark_notification_read",
                args=[self.notification.id],
            )
        )

        self.assertEqual(response.status_code, 302)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)


class ResumeDownloadSecurityTests(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            email="resume_student@example.com",
            password="StrongPass!9284",
        )

        self.admin = User.objects.create_user(
            email="resume_admin@example.com",
            password="StrongPass!9284",
            role="ADMIN",
        )

        self.profile = StudentProfile.objects.get(user=self.student)

        self.company = Company.objects.create(
            name="Resume Test Company",
        )

        self.job = Job.objects.create(
            company=self.company,
            title="Backend Developer",
            description="Resume download security testing",
            status=Job.Status.OPEN,
        )

        self.application = Application.objects.create(
            student=self.profile,
            job=self.job,
        )

        self.download_url = reverse(
            "admin_download_applicant_resume",
            args=[self.application.id],
        )

    def test_admin_can_download_resume(self):
        self.profile.resume.name = "student_resumes/test-resume.pdf"
        self.profile.save(update_fields=["resume"])

        pdf_content = b"%PDF-1.4 test resume content"

        with patch.object(
            self.profile.resume.storage,
            "open",
            return_value=BytesIO(pdf_content),
        ):
            self.client.force_login(self.admin)

            response = self.client.get(self.download_url)

            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                b"".join(response.streaming_content),
                pdf_content,
            )
            self.assertIn(
                "attachment",
                response["Content-Disposition"],
            )
            self.assertEqual(
                response["Content-Type"],
                "application/pdf",
            )
            self.assertEqual(
                response["X-Content-Type-Options"],
                "nosniff",
            )

    def test_student_cannot_download_resume(self):
        self.client.force_login(self.student)

        response = self.client.get(self.download_url)

        self.assertEqual(response.status_code, 403)

    def test_anonymous_user_cannot_download_resume(self):
        response = self.client.get(self.download_url)

        self.assertEqual(response.status_code, 302)

    def test_missing_resume_returns_404(self):
        self.client.force_login(self.admin)

        response = self.client.get(self.download_url)

        self.assertEqual(response.status_code, 404)

    def test_missing_physical_resume_file_returns_404(self):
        self.profile.resume.name = "student_resumes/missing-resume.pdf"
        self.profile.save(update_fields=["resume"])

        with patch.object(
            self.profile.resume.storage,
            "open",
            side_effect=FileNotFoundError,
        ):
            self.client.force_login(self.admin)

            response = self.client.get(self.download_url)

            self.assertEqual(response.status_code, 404)
