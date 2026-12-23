from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import serializers, status
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.db import transaction
from drf_spectacular.utils import extend_schema
from .email_services import account_email_token, send_password_reset_email, send_verification_email
from .throttles import AccountEmailRateThrottle, LoginRateThrottle
from .models import User
from .serializers import (
    AccountEmailTokenSerializer, CompanyRegistrationSerializer, CurrentUserSerializer, EmailAddressSerializer,
    PasswordChangeSerializer, StudentRegistrationSerializer, UniversityRegistrationSerializer,
    UniversityRepresentativeRegistrationSerializer, PasswordResetConfirmSerializer,
)


class EmailVerifiedTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        if not user.email_verified:
            raise AuthenticationFailed("Verify your email before signing in.", code="email_not_verified")
        return super().get_token(user)


class EmailAwareTokenObtainPairView(TokenObtainPairView):
    throttle_classes = (LoginRateThrottle,)
    serializer_class = EmailVerifiedTokenObtainPairSerializer


class StudentRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = StudentRegistrationSerializer


class CompanyRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = CompanyRegistrationSerializer


class UniversityRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = UniversityRegistrationSerializer


class UniversityRepresentativeRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = UniversityRepresentativeRegistrationSerializer


class CurrentUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = CurrentUserSerializer

    def get(self, request):
        return Response(CurrentUserSerializer(request.user).data)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class LogoutView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = LogoutSerializer

    @extend_schema(request=LogoutSerializer, responses={204: None})
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            refresh = RefreshToken(serializer.validated_data["refresh"])
            if str(refresh.get("user_id")) != str(request.user.pk):
                raise ValidationError({"refresh": "This token does not belong to the authenticated account."})
            refresh.blacklist()
        except TokenError as exc:
            raise ValidationError({"refresh": "Refresh token is invalid or already revoked."}) from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordChangeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = PasswordChangeSerializer

    @extend_schema(request=PasswordChangeSerializer, responses={204: None})
    @transaction.atomic
    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=("password",))
        self._blacklist_existing_refresh_tokens(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @staticmethod
    def _blacklist_existing_refresh_tokens(user):
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
        for token in OutstandingToken.objects.filter(user=user).iterator():
            BlacklistedToken.objects.get_or_create(token=token)


class EmailVerificationView(APIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = AccountEmailTokenSerializer

    @extend_schema(request=AccountEmailTokenSerializer, responses={200: CurrentUserSerializer})
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(serializer.validated_data["uid"])))
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            raise ValidationError({"token": "This verification link is invalid or expired."})
        if user.email_verified or not account_email_token.check_token(user, serializer.validated_data["token"]):
            raise ValidationError({"token": "This verification link is invalid or expired."})
        user.email_verified = True
        user.save(update_fields=("email_verified",))
        return Response(CurrentUserSerializer(user).data)


class ResendVerificationEmailView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (AccountEmailRateThrottle,)
    serializer_class = EmailAddressSerializer

    @extend_schema(request=EmailAddressSerializer, responses={200: None})
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data["email"], is_active=True, email_verified=False).first()
        if user:
            send_verification_email(user)
        return Response({"detail": "If the account needs verification, an email has been sent."})


class PasswordResetRequestView(APIView):
    permission_classes = (permissions.AllowAny,)
    throttle_classes = (AccountEmailRateThrottle,)
    serializer_class = EmailAddressSerializer

    @extend_schema(request=EmailAddressSerializer, responses={200: None})
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data["email"], is_active=True).first()
        if user:
            send_password_reset_email(user)
        return Response({"detail": "If the account exists, a password reset email has been sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = PasswordResetConfirmSerializer
    throttle_classes = (AccountEmailRateThrottle,)

    @extend_schema(request=PasswordResetConfirmSerializer, responses={200: None})
    @transaction.atomic
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(serializer.validated_data["uid"])))
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            raise ValidationError({"token": "This password reset link is invalid or expired."})
        if not account_email_token.check_token(user, serializer.validated_data["token"]):
            raise ValidationError({"token": "This password reset link is invalid or expired."})
        from django.contrib.auth.password_validation import validate_password
        validate_password(serializer.validated_data["new_password"], user)
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=("password",))
        PasswordChangeView._blacklist_existing_refresh_tokens(user)
        return Response({"detail": "Password has been reset."})
