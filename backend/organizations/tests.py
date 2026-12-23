from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from notifications.models import Notification
from opportunities.models import Opportunity, UniversityOpportunityRepost, UniversityOpportunityValidation
from organizations.models import UniversityProfile, UniversityRepresentative
from profiles.models import StudentProfile
from taxonomy.models import Country


class UniversityManagementApiTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.get(code="DZ")
        self.university, self.owner, self.owner_rep = self.create_university("University A", "university-a@example.com")
        self.other_university, self.other_owner, self.other_rep = self.create_university("University B", "university-b@example.com")
        self.student_user = User.objects.create_user(email="student-a@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.student = StudentProfile.objects.create(user=self.student_user, university=self.university)
        self.other_student_user = User.objects.create_user(email="student-b@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.other_student = StudentProfile.objects.create(user=self.other_student_user, university=self.other_university)
        self.admin = User.objects.create_superuser(email="admin@example.com", password="AdminPass12345!", role=User.Role.STUDENT)
        company_user = User.objects.create_user(email="company@example.com", password="Pass12345!", role=User.Role.COMPANY)
        from organizations.models import CompanyProfile
        self.company = CompanyProfile.objects.create(user=company_user, name="Northstar", country=self.country)
        self.company_user = company_user
        self.opportunity = Opportunity.objects.create(
            title="PFE Backend", company=self.company, description="Build a service", opportunity_type=Opportunity.Type.PFE,
            status=Opportunity.Status.PUBLISHED, country=self.country,
            application_deadline=timezone.now() + timedelta(days=10),
        )

    def create_university(self, name, email):
        user = User.objects.create_user(email=email, password="Pass12345!", role=User.Role.UNIVERSITY_REPRESENTATIVE)
        university = UniversityProfile.objects.create(user=user, name=name, country=self.country)
        representative = UniversityRepresentative.objects.create(user=user, university=university)
        return university, user, representative

    def verify(self, university, representative):
        self.client.force_authenticate(self.admin)
        uni_response = self.client.patch(
            reverse("admin-university-verification", args=(university.pk,)), {"verified": True}, format="json"
        )
        rep_response = self.client.patch(
            reverse("admin-university-representative-review", args=(representative.pk,)),
            {"status": UniversityRepresentative.Status.VERIFIED, "review_note": "Institution confirmed"}, format="json",
        )
        self.assertEqual(uni_response.status_code, status.HTTP_200_OK)
        self.assertEqual(rep_response.status_code, status.HTTP_200_OK)
        university.refresh_from_db()
        representative.refresh_from_db()
        representative.user.refresh_from_db()

    def test_representative_registration_is_pending_and_admin_verified(self):
        response = self.client.post(reverse("register-university-representative"), {
            "email": "professor@example.com", "password": "Pass12345!", "first_name": "Samir",
            "last_name": "Benali", "university": self.university.pk,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="professor@example.com")
        self.assertTrue(user.email_verified)
        representative = user.university_representative
        self.assertEqual(representative.university, self.university)
        self.assertEqual(representative.status, UniversityRepresentative.Status.PENDING)
        login = self.client.post(reverse("token-obtain-pair"), {
            "email": user.email, "password": "Pass12345!",
        }, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertIn("access", login.data)
        self.client.force_authenticate(self.admin)
        review_queue = self.client.get(reverse("admin-university-representative-list"), {"status": "PENDING"})
        self.assertEqual(review_queue.status_code, status.HTTP_200_OK)
        self.assertIn(representative.pk, [item["id"] for item in review_queue.data["results"]])
        self.client.force_authenticate(user)
        denied = self.client.get(reverse("university-validation-list"))
        self.assertEqual(denied.status_code, status.HTTP_403_FORBIDDEN)
        self.verify(self.university, representative)
        self.client.force_authenticate(user)
        allowed = self.client.get(reverse("university-validation-list"))
        self.assertEqual(allowed.status_code, status.HTTP_200_OK)

    def test_representative_manages_own_university_profile_and_dashboard(self):
        self.client.force_authenticate(self.owner)
        dashboard = self.client.get(reverse("university-dashboard"))
        self.assertEqual(dashboard.status_code, status.HTTP_200_OK)
        profile = self.client.get(reverse("university-me"))
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data["id"], self.university.pk)
        updated = self.client.patch(reverse("university-me"), {"description": "Managed by its representative."}, format="json")
        self.assertEqual(updated.status_code, status.HTTP_200_OK)
        self.university.refresh_from_db()
        self.assertEqual(self.university.description, "Managed by its representative.")

        self.client.force_authenticate(self.other_owner)
        other_profile = self.client.get(reverse("university-me"))
        self.assertEqual(other_profile.status_code, status.HTTP_200_OK)
        self.assertEqual(other_profile.data["id"], self.other_university.pk)
    def test_announcement_draft_publish_and_student_audience(self):
        self.client.force_authenticate(self.owner)
        created = self.client.post(reverse("university-announcement-list"), {
            "title": "Career fair", "content": "Meet employers next week.",
        }, format="json")
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(created.data["status"], "DRAFT")
        blocked = self.client.post(reverse("university-announcement-publish", args=(created.data["id"],)))
        self.assertEqual(blocked.status_code, status.HTTP_403_FORBIDDEN)
        self.verify(self.university, self.owner_rep)
        self.client.force_authenticate(self.owner)
        published = self.client.post(reverse("university-announcement-publish", args=(created.data["id"],)))
        self.assertEqual(published.status_code, status.HTTP_200_OK)
        self.assertEqual(published.data["status"], "PUBLISHED")
        republished = self.client.post(reverse("university-announcement-publish", args=(created.data["id"],)))
        self.assertEqual(republished.status_code, status.HTTP_200_OK)
        self.assertEqual(Notification.objects.filter(user=self.student_user, category="UNIVERSITY_ANNOUNCEMENT").count(), 1)
        self.assertFalse(Notification.objects.filter(user=self.other_student_user, category="UNIVERSITY_ANNOUNCEMENT").exists())
        self.client.force_authenticate(self.student_user)
        own_feed = self.client.get(reverse("student-university-announcements"))
        self.assertEqual(own_feed.status_code, status.HTTP_200_OK)
        self.assertEqual(own_feed.data["count"], 1)
        self.client.force_authenticate(self.other_student_user)
        other_feed = self.client.get(reverse("student-university-announcements"))
        self.assertEqual(other_feed.data["count"], 0)

    def test_validation_requires_verified_representative_and_rejection_reason(self):
        validation_url = f"/api/v1/companies/me/opportunities/{self.opportunity.pk}/university-validations/"
        self.client.force_authenticate(self.company_user)
        submitted = self.client.post(validation_url, {"university": self.university.pk}, format="json")
        self.assertEqual(submitted.status_code, status.HTTP_201_CREATED)
        duplicate = self.client.post(validation_url, {"university": self.university.pk}, format="json")
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)
        validation = UniversityOpportunityValidation.objects.get(opportunity=self.opportunity)
        self.client.force_authenticate(self.owner)
        blocked = self.client.patch(reverse("university-validation-decision", args=(validation.pk,)), {"status": "REJECTED"}, format="json")
        self.assertEqual(blocked.status_code, status.HTTP_403_FORBIDDEN)
        self.verify(self.university, self.owner_rep)
        self.client.force_authenticate(self.owner)
        missing_reason = self.client.patch(reverse("university-validation-decision", args=(validation.pk,)), {"status": "REJECTED"}, format="json")
        self.assertEqual(missing_reason.status_code, status.HTTP_400_BAD_REQUEST)
        rejected = self.client.patch(reverse("university-validation-decision", args=(validation.pk,)), {"status": "REJECTED", "comment": "Insufficient supervision details."}, format="json")
        self.assertEqual(rejected.status_code, status.HTTP_200_OK)
        self.assertEqual(rejected.data["reviewed_by"], self.owner.pk)

    def test_approved_validation_and_repost_notify_only_affiliated_students(self):
        validation = UniversityOpportunityValidation.objects.create(
            university=self.university, opportunity=self.opportunity, requested_by=self.company_user,
        )
        self.verify(self.university, self.owner_rep)
        self.client.force_authenticate(self.owner)
        approved = self.client.patch(reverse("university-validation-decision", args=(validation.pk,)), {"status": "APPROVED"}, format="json")
        self.assertEqual(approved.status_code, status.HTTP_200_OK)
        self.assertEqual(Notification.objects.filter(user=self.student_user, category="UNIVERSITY_VALIDATION").count(), 1)
        self.verify(self.other_university, self.other_rep)
        self.client.force_authenticate(self.other_owner)
        hidden = self.client.get(reverse("university-validation-list"))
        self.assertEqual(hidden.status_code, status.HTTP_200_OK)
        self.assertEqual(hidden.data["count"], 0)
        self.client.force_authenticate(self.owner)
        reposted = self.client.post(reverse("university-repost-list"), {"opportunity": self.opportunity.pk}, format="json")
        self.assertEqual(reposted.status_code, status.HTTP_201_CREATED)
        duplicate = self.client.post(reverse("university-repost-list"), {"opportunity": self.opportunity.pk}, format="json")
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Opportunity.objects.count(), 1)
        self.assertEqual(Notification.objects.filter(user=self.student_user, category="UNIVERSITY_REPOST").count(), 1)
        self.assertFalse(Notification.objects.filter(user=self.other_student_user, category="UNIVERSITY_REPOST").exists())
        repost = UniversityOpportunityRepost.objects.get(university=self.university, opportunity=self.opportunity)
        self.client.force_authenticate(self.other_owner)
        forbidden_delete = self.client.delete(reverse("university-repost-detail", args=(repost.pk,)))
        self.assertEqual(forbidden_delete.status_code, status.HTTP_404_NOT_FOUND)
        self.client.force_authenticate(self.student_user)
        feed = self.client.get(reverse("student-university-reposts"))
        self.assertEqual(feed.data["count"], 1)
        self.client.force_authenticate(self.owner)
        removed = self.client.delete(reverse("university-repost-detail", args=(repost.pk,)))
        self.assertEqual(removed.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(Opportunity.objects.filter(pk=self.opportunity.pk).exists())


class CompanyApiOwnershipTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.get(code="DZ")
        self.user = User.objects.create_user(email="owner-company@example.com", password="Pass12345!", role=User.Role.COMPANY)
        self.company = self.make_company(self.user, "Owner Company")
        self.other_user = User.objects.create_user(email="other-company@example.com", password="Pass12345!", role=User.Role.COMPANY)
        self.other_company = self.make_company(self.other_user, "Other Company")

    @staticmethod
    def make_company(user, name):
        from organizations.models import CompanyProfile
        return CompanyProfile.objects.create(user=user, name=name, country=Country.objects.get(code="DZ"))

    def test_company_profile_and_opportunity_crud_are_owner_scoped(self):
        self.client.force_authenticate(self.user)
        profile = self.client.patch(reverse("company-me"), {"city": "Algiers"}, format="json")
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        create = self.client.post("/api/v1/companies/me/opportunities/", {
            "title": "Data internship", "description": "Build data tools", "opportunity_type": "INTERNSHIP",
            "country": self.country.pk, "city": "Algiers",
            "application_deadline": (timezone.now() + timedelta(days=5)).isoformat(),
        }, format="json")
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        opportunity_id = create.data["id"]
        self.client.force_authenticate(self.other_user)
        hidden = self.client.get(f"/api/v1/companies/me/opportunities/{opportunity_id}/")
        self.assertEqual(hidden.status_code, status.HTTP_404_NOT_FOUND)
        self.client.force_authenticate(self.user)
        update = self.client.patch(f"/api/v1/companies/me/opportunities/{opportunity_id}/", {"status": "PUBLISHED"}, format="json")
        self.assertEqual(update.status_code, status.HTTP_200_OK)
        self.client.force_authenticate(self.other_user)
        denied_update = self.client.patch(f"/api/v1/companies/me/opportunities/{opportunity_id}/", {"status": "CLOSED"}, format="json")
        self.assertEqual(denied_update.status_code, status.HTTP_404_NOT_FOUND)
