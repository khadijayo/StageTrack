from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from opportunities.models import Opportunity
from organizations.models import CompanyProfile
from profiles.models import StudentProfile
from taxonomy.models import Country
from .models import Application


class ApplicationApiTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.create(name="Algeria", slug="algeria", code="DZ")
        self.student_user = User.objects.create_user(email="student@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.student = StudentProfile.objects.create(user=self.student_user, country=self.country)
        self.company_user = User.objects.create_user(email="company@example.com", password="Pass12345!", role=User.Role.COMPANY)
        self.company = CompanyProfile.objects.create(user=self.company_user, name="Northstar", country=self.country)
        self.offer = Opportunity.objects.create(
            title="Backend Intern", company=self.company, description="Build APIs", opportunity_type=Opportunity.Type.INTERNSHIP,
            status=Opportunity.Status.PUBLISHED, country=self.country, application_deadline=timezone.now() + timedelta(days=5),
        )

    def test_student_can_apply_once_and_company_can_update_status(self):
        self.client.force_authenticate(self.student_user)
        url = reverse("opportunity-apply", args=(self.offer.pk,))
        response = self.client.post(url, {"cover_letter": "I am interested"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        application = Application.objects.get(student=self.student, opportunity=self.offer)
        duplicate = self.client.post(url, {}, format="json")
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)
        self.client.force_authenticate(self.company_user)
        changed = self.client.patch(reverse("application-status", args=(application.pk,)), {"status": "UNDER_REVIEW", "note": "Initial review"}, format="json")
        self.assertEqual(changed.status_code, status.HTTP_200_OK)
        self.assertEqual(application.status_history.count(), 2)

    def test_student_cannot_change_application_status(self):
        application = Application.objects.create(student=self.student, opportunity=self.offer)
        self.client.force_authenticate(self.student_user)
        response = self.client.patch(reverse("application-status", args=(application.pk,)), {"status": "ACCEPTED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_company_cannot_view_another_companys_application(self):
        application = Application.objects.create(student=self.student, opportunity=self.offer)
        other_user = User.objects.create_user(email="other@example.com", password="Pass12345!", role=User.Role.COMPANY)
        self.client.force_authenticate(other_user)
        response = self.client.get(reverse("application-detail", args=(application.pk,)))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
