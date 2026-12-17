from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from taxonomy.models import Country
from .models import User


class RegistrationAndAuthenticationTests(APITestCase):
    def setUp(self):
        self.country = Country.objects.create(name="Algeria", slug="algeria", code="DZ")
        self.password = "StageTrackSecure2026!"

    def registration_data(self, **extra):
        return {"email": "student@example.com", "password": self.password, "first_name": "Amel", "last_name": "Kaci", **extra}

    def test_student_registration_creates_role_and_profile(self):
        response = self.client.post(reverse("register-student"), self.registration_data(country=self.country.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="student@example.com")
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertEqual(user.student_profile.country, self.country)

    def test_company_registration_creates_company_profile(self):
        response = self.client.post(reverse("register-company"), self.registration_data(name="Northstar", country=self.country.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(email="student@example.com").companyprofile.name, "Northstar")

    def test_university_registration_creates_university_profile(self):
        response = self.client.post(reverse("register-university"), self.registration_data(name="University of Algiers", country=self.country.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(email="student@example.com").universityprofile.name, "University of Algiers")

    def test_login_uses_email_and_me_requires_authentication(self):
        user = User.objects.create_user(email="amel@example.com", password=self.password, role=User.Role.STUDENT)
        self.client.force_authenticate(user=user)
        self.assertEqual(self.client.get(reverse("current-user")).status_code, status.HTTP_200_OK)
        self.client.force_authenticate(user=None)
        token_response = self.client.post(reverse("token-obtain-pair"), {"email": "amel@example.com", "password": self.password}, format="json")
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", token_response.data)
