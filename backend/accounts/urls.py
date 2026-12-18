from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import CompanyRegistrationView, CurrentUserView, LogoutView, PasswordChangeView, StudentRegistrationView, UniversityRegistrationView

urlpatterns = [
    path("register/student/", StudentRegistrationView.as_view(), name="register-student"),
    path("register/company/", CompanyRegistrationView.as_view(), name="register-company"),
    path("register/university/", UniversityRegistrationView.as_view(), name="register-university"),
    path("login/", TokenObtainPairView.as_view(), name="token-obtain-pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password/change/", PasswordChangeView.as_view(), name="password-change"),
]
