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
        company = CompanyProfile.objects.create(
            user=company_user,
            name="Company",
            country=country,
        )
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
            SavedOpportunity.objects.create(
                student=student,
                opportunity=opportunity,
            )

        self.client.force_authenticate(user=student_user)
        response = self.client.get(reverse("student-dashboard"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["saved_count"], 6)
        self.assertEqual(len(response.data["saved_opportunities"]), 5)


class StudentProfileOwnershipApiTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.create(
            name="Algeria",
            slug="algeria",
            code="DZ",
        )
        self.user = User.objects.create_user(
            email="student@example.com",
            password="Pass12345!",
            role=User.Role.STUDENT,
        )
        self.profile = StudentProfile.objects.create(
            user=self.user,
            country=self.country,
            city="Algiers",
        )

        other_user = User.objects.create_user(
            email="other@example.com",
            password="Pass12345!",
            role=User.Role.STUDENT,
        )
        self.other_profile = StudentProfile.objects.create(user=other_user)

    def test_student_can_read_and_update_only_own_profile(self):
        self.client.force_authenticate(self.user)
        url = reverse("student-me")

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["city"], "Algiers")

        updated = self.client.patch(url, {"city": "Oran"}, format="json")
        self.assertEqual(updated.status_code, status.HTTP_200_OK)

        self.profile.refresh_from_db()
        self.other_profile.refresh_from_db()

        self.assertEqual(self.profile.city, "Oran")
        self.assertEqual(self.other_profile.city, "")

    def test_project_and_experience_detail_are_owner_scoped(self):
        self.client.force_authenticate(self.user)

        project = self.client.post(
            reverse("student-project-list"),
            {"title": "API project"},
            format="json",
        )
        self.assertEqual(project.status_code, status.HTTP_201_CREATED)

        experience = self.client.post(
            reverse("student-experience-list"),
            {
                "title": "Intern",
                "organization_name": "Northstar",
            },
            format="json",
        )
        self.assertEqual(experience.status_code, status.HTTP_201_CREATED)

        other_user = self.other_profile.user
        self.client.force_authenticate(other_user)

        hidden_project = self.client.get(
            reverse("student-project-detail", args=(project.data["id"],))
        )
        hidden_experience = self.client.delete(
            reverse("student-experience-detail", args=(experience.data["id"],))
        )

        self.assertEqual(hidden_project.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(hidden_experience.status_code, status.HTTP_404_NOT_FOUND)