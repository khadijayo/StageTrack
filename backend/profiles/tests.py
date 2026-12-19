from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from opportunities.models import Opportunity, SavedOpportunity
from organizations.models import CompanyProfile
from taxonomy.models import Country
from .models import StudentProfile


class StudentDashboardTests(APITestCase):
    def test_dashboard_returns_total_saved_count_beyond_recent_items(self):
        country = Country.objects.create(name="Algeria", slug="algeria", code="DZ")
        student_user = User.objects.create_user(
            email="student@example.com",
            password="SecurePassword2026!",
            role=User.Role.STUDENT,
        )
        student = StudentProfile.objects.create(user=student_user)
        company_user = User.objects.create_user(
            email="company@example.com",
            password="SecurePassword2026!",
            role=User.Role.COMPANY,
        )
        company = CompanyProfile.objects.create(user=company_user, name="Company", country=country)
        deadline = timezone.now() + timedelta(days=30)

        for index in range(6):
            opportunity = Opportunity.objects.create(
                title=f"Opportunity {index}",
                company=company,
                description="Internship opportunity",
                opportunity_type=Opportunity.Type.INTERNSHIP,
                country=country,
                application_deadline=deadline,
            )
            SavedOpportunity.objects.create(student=student, opportunity=opportunity)

        self.client.force_authenticate(user=student_user)
        response = self.client.get(reverse("student-dashboard"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["saved_count"], 6)
        self.assertEqual(len(response.data["saved_opportunities"]), 5)
