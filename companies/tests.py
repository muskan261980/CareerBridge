from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from companies.models import Company

User = get_user_model()


class CompanySecurityTests(TestCase):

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

        self.company = Company.objects.create(
            name="Security Test Company",
        )

    def test_anonymous_user_cannot_access_company_list(self):
        response = self.client.get(
            reverse("company_list")
        )

        self.assertEqual(response.status_code, 302)

    def test_student_cannot_access_company_list(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("company_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_company_list(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse("company_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_student_cannot_access_company_create(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("company_create")
        )

        self.assertEqual(response.status_code, 403)

    def test_company_delete_rejects_get_request(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                "company_delete",
                args=[self.company.id],
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            Company.objects.filter(
                id=self.company.id
            ).exists()
        )