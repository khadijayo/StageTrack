from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from opportunities.models import Opportunity
from organizations.models import CompanyProfile, UniversityProfile
from profiles.models import StudentProfile
from taxonomy.models import Country, DegreeLevel, Skill, Specialty
from .models import Application


class ApplicationApiTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.get(code="DZ")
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

    def test_perfectly_matched_student_can_apply(self):
        degree = DegreeLevel.objects.create(name="Master's", slug="masters")
        specialty = Specialty.objects.create(name="Software Engineering", slug="software-engineering")
        skill = Skill.objects.create(name="Python", slug="python")
        self.student.degree_level = degree
        self.student.specialty = specialty
        self.student.save()
        self.student.skills.add(skill)
        self.offer.degree_requirements.add(degree)
        self.offer.specialty_requirements.add(specialty)
        self.offer.required_skills.add(skill)

        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_with_no_matching_skills_can_apply(self):
        skill = Skill.objects.create(name="Python", slug="python")
        self.offer.required_skills.add(skill)
        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_different_degree_specialty_university_and_country_do_not_block_application(self):
        degree = DegreeLevel.objects.create(name="Doctorate", slug="doctorate")
        specialty = Specialty.objects.create(name="Cybersecurity", slug="cybersecurity")
        foreign_country = Country.objects.get(code="US")
        university_user = User.objects.create_user(
            email="university@example.com", password="Pass12345!", role=User.Role.UNIVERSITY_REPRESENTATIVE,
        )
        university = UniversityProfile.objects.create(
            user=university_user, name="Other Institute", country=foreign_country,
        )
        self.offer.degree_requirements.add(degree)
        self.offer.specialty_requirements.add(specialty)
        self.offer.eligible_universities.add(university)
        self.offer.eligible_countries.add(foreign_country)
        self.offer.applicant_scope = Opportunity.ApplicantScope.INTERNATIONAL
        self.offer.save(update_fields=("applicant_scope",))

        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_incomplete_student_profile_can_apply(self):
        self.student.country = None
        self.student.city = ""
        self.student.university = None
        self.student.degree_level = None
        self.student.specialty = None
        self.student.save()
        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_without_profile_record_can_apply(self):
        self.student.delete()
        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(StudentProfile.objects.filter(user=self.student_user).exists())

    def test_incomplete_profile_can_still_get_match_guidance(self):
        self.student.delete()
        skill = Skill.objects.create(name="Python", slug="python")
        self.offer.required_skills.add(skill)
        self.client.force_authenticate(self.student_user)
        match = self.client.get(reverse("opportunity-skill-match", args=(self.offer.pk,)))
        self.assertEqual(match.status_code, status.HTTP_200_OK)
        self.assertEqual(match.data["compatibility_percentage"], 0)
        self.assertEqual(match.data["missing_skills"][0]["name"], "Python")

    def test_non_student_cannot_apply(self):
        self.client.force_authenticate(self.company_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_apply(self):
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_closed_opportunity_rejects_application(self):
        self.offer.status = Opportunity.Status.CLOSED
        self.offer.save(update_fields=("status",))
        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_expired_opportunity_rejects_application(self):
        self.offer.application_deadline = timezone.now() - timedelta(minutes=1)
        self.offer.save(update_fields=("application_deadline",))
        self.client.force_authenticate(self.student_user)
        response = self.client.post(reverse("opportunity-apply", args=(self.offer.pk,)), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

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
