from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


class AccountSecurityTests(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(
            email="student@example.com",
            password="StrongPass!9284",
        )

        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="StrongPass!9284",
            role="ADMIN",
        )

    def test_public_registration_creates_student_account(self):
        response = self.client.post(
            reverse("register"),
            {
                "first_name": "Test",
                "last_name": "Student",
                "email": "newstudent@example.com",
                "password1": "StrongPass!9284",
                "password2": "StrongPass!9284",
                "role": "ADMIN",
            },
        )

        self.assertEqual(response.status_code, 302)

        new_user = User.objects.get(
            email="newstudent@example.com"
        )

        self.assertEqual(new_user.role, "STUDENT")
        self.assertFalse(new_user.is_staff)
        self.assertFalse(new_user.is_superuser)

    def test_anonymous_user_cannot_access_dashboard(self):
        response = self.client.get(
            reverse("dashboard")
        )

        self.assertEqual(response.status_code, 302)

    def test_student_cannot_access_admin_dashboard(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_cannot_access_student_dashboard(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("student_dashboard")
        )

        self.assertEqual(response.status_code, 403)

    def test_student_can_access_student_dashboard(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("student_dashboard")
        )

        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_admin_dashboard(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("admin_dashboard")
        )

        self.assertEqual(response.status_code, 200)