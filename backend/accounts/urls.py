from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (CompanyRegistrationView, CurrentUserView, EmailAwareTokenObtainPairView,
    EmailVerificationView, LogoutView, PasswordChangeView, PasswordResetConfirmView,
    PasswordResetRequestView, ResendVerificationEmailView, StudentRegistrationView,
    UniversityRegistrationView, UniversityRepresentativeRegistrationView)

urlpatterns = [
    path("register/student/", StudentRegistrationView.as_view(), name="register-student"),
    path("register/company/", CompanyRegistrationView.as_view(), name="register-company"),
    path("register/university/", UniversityRegistrationView.as_view(), name="register-university"),
    path("register/university-representative/", UniversityRepresentativeRegistrationView.as_view(), name="register-university-representative"),
    path("login/", EmailAwareTokenObtainPairView.as_view(), name="token-obtain-pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password/change/", PasswordChangeView.as_view(), name="password-change"),
    path("email/verify/", EmailVerificationView.as_view(), name="email-verify"),
    path("email/verification/resend/", ResendVerificationEmailView.as_view(), name="email-verification-resend"),
    path("password/reset/", PasswordResetRequestView.as_view(), name="password-reset-request"),
    path("password/reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
]
