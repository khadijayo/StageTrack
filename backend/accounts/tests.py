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

    def test_student_registration_saves_custom_academic_details(self):
        response = self.client.post(
            reverse("register-student"),
            self.registration_data(
                country_name="Tunisie",
                city="Sfax",
                university_name="Institut Supérieur d'Informatique",
                degree_level_name="Master 2",
                specialty_name="Intelligence artificielle",
            ),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        profile = User.objects.get(email="student@example.com").student_profile
        self.assertEqual(profile.university_name, "Institut Supérieur d'Informatique")
        self.assertEqual(profile.degree_level_name, "Master 2")
        self.assertEqual(profile.specialty_name, "Intelligence artificielle")
        self.assertEqual(profile.country_name, "Tunisie")
        self.assertEqual(profile.city, "Sfax")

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

    def test_password_change_requires_current_password_and_updates_login(self):
        user = User.objects.create_user(email="change@example.com", password=self.password, role=User.Role.STUDENT)
        self.client.force_authenticate(user=user)
        url = reverse("password-change")
        self.assertEqual(self.client.post(url, {"current_password": "wrong", "new_password": "NewSecurePassword2026!"}, format="json").status_code, status.HTTP_400_BAD_REQUEST)
        response = self.client.post(url, {"current_password": self.password, "new_password": "NewSecurePassword2026!"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.client.force_authenticate(user=None)
        login = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": "NewSecurePassword2026!"}, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)

    def test_logout_blacklists_refresh_token(self):
        user = User.objects.create_user(email="logout@example.com", password=self.password, role=User.Role.STUDENT)
        self.client.force_authenticate(user=user)
        token = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": self.password}, format="json").data["refresh"]
        response = self.client.post(reverse("logout"), {"refresh": token}, format="json")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        refresh = self.client.post(reverse("token-refresh"), {"refresh": token}, format="json")
        self.assertEqual(refresh.status_code, status.HTTP_401_UNAUTHORIZED)
