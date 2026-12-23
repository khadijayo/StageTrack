from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.db import transaction
from drf_spectacular.utils import extend_schema
from .throttles import LoginRateThrottle
from .models import User
from .serializers import (
    CompanyRegistrationSerializer, CurrentUserSerializer,
    PasswordChangeSerializer, StudentRegistrationSerializer, UniversityRegistrationSerializer,
    UniversityRepresentativeRegistrationSerializer,
)


class EmailAwareTokenObtainPairView(TokenObtainPairView):
    throttle_classes = (LoginRateThrottle,)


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


