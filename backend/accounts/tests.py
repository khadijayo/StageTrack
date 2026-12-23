from django.core import mail
from django.test import override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase
from taxonomy.models import Country
from .models import User
from .email_services import account_email_token, send_password_reset_email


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
        self.assertEqual(User.objects.get(email="student@example.com").companyprofile.name, "Northstar")

    def test_university_registration_creates_university_profile(self):
        response = self.client.post(reverse("register-university"), self.registration_data(name="University of Algiers", country=self.country.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(email="student@example.com").universityprofile.name, "University of Algiers")

    def test_company_and_university_registration_accept_numeric_country_id(self):
        for role, endpoint, email, name in (
            ("company", "register-company", "company-country@example.com", "Country Company"),
            ("university", "register-university", "university-country@example.com", "Country University"),
        ):
            data = self.registration_data(email=email, name=name, country=self.country.pk)
            response = self.client.post(reverse(endpoint), data, format="json")
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
            user = User.objects.get(email=email)
            profile = user.companyprofile if role == "company" else user.universityprofile
            self.assertEqual(profile.country_id, self.country.pk)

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

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", FRONTEND_URL="https://stage.example")
    def test_email_verification_is_required_for_login_and_token_is_single_use(self):
        response = self.client.post(reverse("register-student"), {
            "email": "verify@example.com", "password": self.password, "first_name": "Amel",
            "country": self.country.pk,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="verify@example.com")
        self.assertFalse(user.email_verified)
        blocked_login = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": self.password}, format="json")
        self.assertEqual(blocked_login.status_code, status.HTTP_401_UNAUTHORIZED)
        token = account_email_token.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        verified = self.client.post(reverse("email-verify"), {"uid": uid, "token": token}, format="json")
        self.assertEqual(verified.status_code, status.HTTP_200_OK)
        self.assertTrue(verified.data["email_verified"])
        replay = self.client.post(reverse("email-verify"), {"uid": uid, "token": token}, format="json")
        self.assertEqual(replay.status_code, status.HTTP_400_BAD_REQUEST)
        login = self.client.post(reverse("token-obtain-pair"), {"email": user.email, "password": self.password}, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", FRONTEND_URL="https://stage.example")
    def test_password_reset_email_and_confirmation_change_password(self):
        user = User.objects.create_user(email="reset@example.com", password=self.password, role=User.Role.STUDENT)
        self.assertTrue(send_password_reset_email(user))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("reset-password?uid=", mail.outbox[0].body)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = account_email_token.make_token(user)
        response = self.client.post(reverse("password-reset-confirm"), {
            "uid": uid, "token": token, "new_password": "AnotherSecure2026!",
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(User.objects.get(pk=user.pk).check_password("AnotherSecure2026!"))

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", FRONTEND_URL="https://stage.example")
    def test_resend_verification_is_generic_and_sends_only_for_unverified_user(self):
        user = User.objects.create_user(email="pending@example.com", password=self.password, role=User.Role.STUDENT, email_verified=False)
        response = self.client.post(reverse("email-verification-resend"), {"email": user.email}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)
        generic = self.client.post(reverse("email-verification-resend"), {"email": "missing@example.com"}, format="json")
        self.assertEqual(generic.data["detail"], response.data["detail"])
