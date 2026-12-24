from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from organizations.models import CompanyProfile
from profiles.models import StudentProfile
from taxonomy.models import Country, DegreeLevel, Skill
from .models import Opportunity
from .services import calculate_skill_match, check_eligibility


class OpportunityRulesTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.get(code="DZ")
        company_user = User.objects.create_user(email="company@example.com", password="Pass12345!", role=User.Role.COMPANY)
        self.company = CompanyProfile.objects.create(user=company_user, name="Northstar", country=self.country)
        student_user = User.objects.create_user(email="student@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.student = StudentProfile.objects.create(user=student_user, country=self.country)
        self.offer = Opportunity.objects.create(
            title="Backend Intern", company=self.company, description="Build APIs", opportunity_type=Opportunity.Type.INTERNSHIP,
            status=Opportunity.Status.PUBLISHED, country=self.country, application_deadline=timezone.now() + timedelta(days=5),
        )

    def test_public_discovery_only_returns_published_open_offers(self):
        Opportunity.objects.create(title="Draft", company=self.company, description="Draft", opportunity_type=Opportunity.Type.PFE, country=self.country, application_deadline=timezone.now() + timedelta(days=5))
        response = self.client.get(reverse("opportunity-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_eligibility_and_skill_compatibility_are_transparent(self):
        python = Skill.objects.create(name="Python", slug="python")
        django = Skill.objects.create(name="Django", slug="django")
        self.offer.required_skills.add(python, django)
        self.student.skills.add(python)
        self.assertTrue(check_eligibility(self.student, self.offer)["eligible"])
        match = calculate_skill_match(self.student, self.offer)
        self.assertEqual(match["compatibility_percentage"], 50)
        self.assertEqual([item["name"] for item in match["missing_skills"]], ["Django"])

    def test_profile_requirements_do_not_change_application_availability(self):
        degree = DegreeLevel.objects.create(name="Doctorate", slug="doctorate")
        self.offer.degree_requirements.add(degree)
        self.offer.applicant_scope = Opportunity.ApplicantScope.INTERNATIONAL
        self.offer.save(update_fields=("applicant_scope",))
        result = check_eligibility(self.student, self.offer)
        self.assertTrue(result["eligible"])
        self.assertEqual(result["reasons"], [])

    def test_closed_and_expired_offers_are_ineligible(self):
        self.offer.status = Opportunity.Status.CLOSED
        self.offer.save()
        self.assertFalse(check_eligibility(self.student, self.offer)["eligible"])

    def test_search_duration_location_company_and_publication_filters(self):
        self.offer.published_at = timezone.now() - timedelta(days=1)
        self.offer.city = "Algiers"
        self.offer.duration_weeks = 12
        self.offer.save()
        newer = Opportunity.objects.create(
            title="Frontend Summer Placement", company=self.company, description="Frontend work",
            opportunity_type=Opportunity.Type.SUMMER_INTERNSHIP, status=Opportunity.Status.PUBLISHED,
            country=self.country, city="Oran", duration_weeks=6,
            published_at=timezone.now(), application_deadline=timezone.now() + timedelta(days=8),
        )
        url = reverse("opportunity-list")
        response = self.client.get(url, {"search": "Frontend", "duration_max": 8, "city": "oran", "company": self.company.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([row["id"] for row in response.data["results"]], [newer.pk])
        filtered = self.client.get(url, {"published_after": (timezone.now() - timedelta(hours=1)).isoformat()})
        self.assertEqual([row["id"] for row in filtered.data["results"]], [newer.pk])
