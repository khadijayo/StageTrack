from django.core import mail
from django.test import override_settings
from django.apps import apps
from django.db import connection
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from taxonomy.models import Country
from .models import User


class RegistrationAndAuthenticationTests(APITestCase):
    def setUp(self):
        self.country, _ = Country.objects.get_or_create(
            code="DZ", defaults={"name": "Algeria", "slug": "algeria"}
        )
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
        user = User.objects.get(email="student@example.com")
        self.assertEqual(user.companyprofile.name, "Northstar")
        self.assertTrue(user.email_verified)
        login = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": self.password}, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)

    def test_university_representative_registration_creates_university_and_logs_in(self):
        response = self.client.post(
            reverse("register-university-representative"),
            self.registration_data(name="University of Algiers", country=self.country.pk),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="student@example.com")
        self.assertEqual(user.universityprofile.name, "University of Algiers")
        self.assertEqual(user.role, User.Role.UNIVERSITY_REPRESENTATIVE)
        self.assertEqual(user.university_representative.university, user.universityprofile)
        self.assertTrue(user.email_verified)
        login = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": self.password}, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)

    def test_company_and_representative_registration_accept_numeric_country_id(self):
        for role, endpoint, email, name in (
            ("company", "register-company", "company-country@example.com", "Country Company"),
            ("university", "register-university-representative", "university-country@example.com", "Country University"),
        ):
            data = self.registration_data(email=email, name=name, country=self.country.pk)
            response = self.client.post(reverse(endpoint), data, format="json")
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
            user = User.objects.get(email=email)
            profile = user.companyprofile if role == "company" else user.universityprofile
            self.assertEqual(profile.country_id, self.country.pk)

    def test_legacy_university_role_conversion_preserves_university_and_representative(self):
        from importlib import import_module
        from types import SimpleNamespace
        from organizations.models import UniversityProfile, UniversityRepresentative

        user = User.objects.create_user(email="legacy-university@example.com", password=self.password, role="UNIVERSITY")
        university = UniversityProfile.objects.create(user=user, name="Legacy University", country=self.country)
        representative = UniversityRepresentative.objects.create(user=user, university=university)
        migration = import_module("accounts.migrations.0004_university_representative_role")
        migration.convert_university_users(apps, SimpleNamespace(connection=connection))
        user.refresh_from_db()
        representative.refresh_from_db()
        self.assertEqual(user.role, User.Role.UNIVERSITY_REPRESENTATIVE)
        self.assertEqual(representative.university_id, university.pk)
        self.assertEqual(representative.user_id, user.pk)

    def test_student_registration_accepts_numeric_country_id(self):
        response = self.client.post(
            reverse("register-student"),
            self.registration_data(email="student-country@example.com", country=self.country.pk),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(User.objects.get(email="student-country@example.com").student_profile.country_id, self.country.pk)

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

    def test_registration_marks_account_verified_and_allows_immediate_login_without_email(self):
        response = self.client.post(reverse("register-student"), {
            "email": "verify@example.com", "password": self.password, "first_name": "Amel",
            "country": self.country.pk,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="verify@example.com")
        self.assertTrue(user.email_verified)
        login = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": self.password}, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)

    def test_email_recovery_routes_are_removed(self):
        self.assertEqual(self.client.post("/api/v1/auth/email/verify/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.post("/api/v1/auth/email/verification/resend/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.post("/api/v1/auth/password/reset/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.post("/api/v1/auth/password/reset/confirm/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.post("/api/v1/auth/register/university/").status_code, status.HTTP_404_NOT_FOUND)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_registration_and_in_app_notification_do_not_send_email(self):
        from notifications.models import Notification

        response = self.client.post(reverse("register-student"), {
            "email": "no-mail@example.com", "password": self.password,
            "first_name": "Amel", "country": self.country.pk,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="no-mail@example.com")
        Notification.objects.create(user=user, title="In-app", message="Still available.")
        self.assertEqual(len(mail.outbox), 0)
