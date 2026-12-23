from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsStudent, IsUniversityRepresentative, university_for_user
from organizations.models import UniversityProfile
from profiles.models import StudentProfile
from .models import ConsentHistory, Placement, PlacementConsent
from .serializers import PlacementConsentSerializer, PlacementSerializer


class UniversityPlacementList(generics.ListAPIView):
    serializer_class = PlacementSerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversityRepresentative)

    def get_queryset(self):
        # University views only include placements for students with active placement consent.
        if getattr(self, "swagger_fake_view", False):
            return Placement.objects.none()
        return Placement.objects.filter(
            university=university_for_user(self.request.user),
            student__consents__university=university_for_user(self.request.user),
            student__consents__scope=PlacementConsent.Scope.PLACEMENT,
            student__consents__granted=True,
        ).select_related("student__user", "company", "university").distinct()


class StudentPlacementList(generics.ListAPIView):
    serializer_class = PlacementSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Placement.objects.none()
        return Placement.objects.filter(student__user=self.request.user).select_related("company", "university")


class StudentConsentList(generics.ListCreateAPIView):
    serializer_class = PlacementConsentSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return PlacementConsent.objects.none()
        return PlacementConsent.objects.filter(student__user=self.request.user)

    def perform_create(self, serializer):
        student = get_object_or_404(StudentProfile, user=self.request.user)
        university = serializer.validated_data["university"]
        if student.university_id != university.id:
            raise ValidationError("Consent can only be recorded for the student's affiliated university.")
        if not serializer.validated_data.get("granted", True):
            raise ValidationError("Use the revoke endpoint to withdraw consent.")
        consent, created = PlacementConsent.objects.get_or_create(
            student=student,
            university=university,
            scope=serializer.validated_data["scope"],
            defaults={"policy_version": serializer.validated_data["policy_version"], "granted": True, "granted_at": timezone.now()},
        )
        if created:
            ConsentHistory.objects.create(consent=consent, granted=True, policy_version=consent.policy_version, changed_by=self.request.user)
            serializer.instance = consent
        elif not consent.granted:
            consent.granted = True
            consent.granted_at = timezone.now()
            consent.revoked_at = None
            consent.policy_version = serializer.validated_data["policy_version"]
            consent.save()
            ConsentHistory.objects.create(consent=consent, granted=True, policy_version=consent.policy_version, changed_by=self.request.user)
            serializer.instance = consent


class StudentConsentRevoke(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)
    serializer_class = PlacementConsentSerializer

    def post(self, request, pk):
        consent = get_object_or_404(PlacementConsent, pk=pk, student__user=request.user)
        if consent.granted:
            consent.granted = False
            consent.revoked_at = timezone.now()
            consent.save(update_fields=("granted", "revoked_at", "updated_at"))
            ConsentHistory.objects.create(consent=consent, granted=False, policy_version=consent.policy_version, changed_by=request.user)
        return Response(PlacementConsentSerializer(consent).data)
