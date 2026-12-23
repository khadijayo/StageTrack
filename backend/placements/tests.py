from datetime import date

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from opportunities.models import Opportunity
from organizations.models import CompanyProfile, UniversityProfile, UniversityRepresentative
from profiles.models import StudentProfile
from taxonomy.models import Country
from .models import Placement, PlacementConsent


class PlacementAndConsentApiTests(APITestCase):
    def setUp(self):
        country = Country.objects.create(name="Algeria", slug="algeria", code="DZ")
        self.uni_user = User.objects.create_user(email="uni@example.com", password="Pass12345!", role=User.Role.UNIVERSITY)
        self.university = UniversityProfile.objects.create(user=self.uni_user, name="University", country=country, verified=True)
        UniversityRepresentative.objects.create(user=self.uni_user, university=self.university, status=UniversityRepresentative.Status.VERIFIED)
        company_user = User.objects.create_user(email="company@example.com", password="Pass12345!", role=User.Role.COMPANY)
        self.company = CompanyProfile.objects.create(user=company_user, name="Company", country=country)
        self.student_user = User.objects.create_user(email="student@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.student = StudentProfile.objects.create(user=self.student_user, university=self.university)
        other_user = User.objects.create_user(email="other@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.other_student = StudentProfile.objects.create(user=other_user, university=self.university)
        self.placement = Placement.objects.create(
            student=self.student, university=self.university, company=self.company, title="PFE placement",
            starts_on=date(2026, 2, 1), status=Placement.Status.IN_PROGRESS,
        )

    def test_student_placements_are_private_and_university_view_requires_consent(self):
        self.client.force_authenticate(self.uni_user)
        self.assertEqual(self.client.get(reverse("university-placement-list")).data["count"], 0)
        self.client.force_authenticate(self.student_user)
        own = self.client.get(reverse("student-placements"))
        self.assertEqual(own.status_code, status.HTTP_200_OK)
        self.assertEqual(own.data["count"], 1)
        self.client.force_authenticate(self.other_student.user)
        other = self.client.get(reverse("student-placements"))
        self.assertEqual(other.data["count"], 0)
        self.client.force_authenticate(self.student_user)
        consent = self.client.post(reverse("student-consents"), {
            "university": self.university.pk, "scope": PlacementConsent.Scope.PLACEMENT,
            "policy_version": "2026-1", "granted": True,
        }, format="json")
        self.assertEqual(consent.status_code, status.HTTP_201_CREATED)
        self.client.force_authenticate(self.uni_user)
        visible = self.client.get(reverse("university-placement-list"))
        self.assertEqual(visible.data["count"], 1)

    def test_consent_can_only_be_revoked_by_owning_student(self):
        consent = PlacementConsent.objects.create(
            student=self.student, university=self.university, scope=PlacementConsent.Scope.PLACEMENT,
            granted=True, policy_version="2026-1",
        )
        self.client.force_authenticate(self.other_student.user)
        denied = self.client.post(reverse("student-consent-revoke", args=(consent.pk,)))
        self.assertEqual(denied.status_code, status.HTTP_404_NOT_FOUND)
        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("student-consent-revoke", args=(consent.pk,)))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        consent.refresh_from_db()
        self.assertFalse(consent.granted)

