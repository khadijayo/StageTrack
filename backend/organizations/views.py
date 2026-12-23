from datetime import timedelta
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema
from accounts.permissions import IsCompany, IsUniversityRepresentative, IsVerifiedUniversityRepresentative, university_for_user
from applications.models import Application
from applications.serializers import ApplicationSerializer
from opportunities.models import Opportunity, UniversityOpportunityRecommendation
from opportunities.serializers import OpportunitySerializer
from placements.models import Placement, PlacementConsent
from .models import CompanyProfile, UniversityAnnouncement, UniversityCompanyPartnership, UniversityProfile, UniversityRepresentative
from .serializers import (CompanySerializer, PartnerCompanySerializer, RepresentativeReviewSerializer,
    UniversityAnnouncementSerializer, UniversityRepresentativeSerializer, UniversitySerializer,
    UniversityVerificationSerializer)
from .dashboard_serializers import CompanyDashboardSerializer, UniversityDashboardSerializer


class PublicCompanyList(generics.ListAPIView):
    queryset = CompanyProfile.objects.select_related("country", "industry").all()
    serializer_class = CompanySerializer
    permission_classes = (permissions.AllowAny,)
    search_fields = ("name", "description", "city")
    filterset_fields = ("country", "industry", "verified")


class PublicCompanyDetail(generics.RetrieveAPIView):
    queryset = CompanyProfile.objects.select_related("country", "industry").all()
    serializer_class = CompanySerializer
    permission_classes = (permissions.AllowAny,)


class CompanyMe(generics.RetrieveUpdateAPIView):
    serializer_class = CompanySerializer
    permission_classes = (permissions.IsAuthenticated, IsCompany)

    def get_object(self):
        return CompanyProfile.objects.get(user=self.request.user)


class PublicUniversityList(generics.ListAPIView):
    queryset = UniversityProfile.objects.select_related("country").prefetch_related("degrees", "specialties").all()
    serializer_class = UniversitySerializer
    permission_classes = (permissions.AllowAny,)
    search_fields = ("name", "description", "city")
    filterset_fields = ("country", "verified")


class PublicUniversityDetail(generics.RetrieveAPIView):
    queryset = UniversityProfile.objects.select_related("country").prefetch_related("degrees", "specialties").all()
    serializer_class = UniversitySerializer
    permission_classes = (permissions.AllowAny,)


class UniversityMe(generics.RetrieveUpdateAPIView):
    serializer_class = UniversitySerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversityRepresentative)

    def get_object(self):
        return get_object_or_404(UniversityProfile, pk=university_for_user(self.request.user).pk)


class UniversityPartnerCompanies(generics.ListAPIView):
    serializer_class = PartnerCompanySerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversityRepresentative)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityCompanyPartnership.objects.none()
        return UniversityCompanyPartnership.objects.filter(university=university_for_user(self.request.user), active=True).select_related("company", "company__country")


class UniversityAnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = UniversityAnnouncementSerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversityRepresentative)
    http_method_names = ("get", "post", "put", "patch", "delete", "head", "options")

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityAnnouncement.objects.none()
        return UniversityAnnouncement.objects.filter(university=university_for_user(self.request.user)).select_related("university", "author")

    def perform_create(self, serializer):
        serializer.save(university=university_for_user(self.request.user), author=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.status == UniversityAnnouncement.Status.PUBLISHED and not IsVerifiedUniversityRepresentative().has_permission(self.request, self):
            raise PermissionDenied("Only a verified representative of a verified university can edit a published announcement.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.status == UniversityAnnouncement.Status.PUBLISHED and not IsVerifiedUniversityRepresentative().has_permission(self.request, self):
            raise PermissionDenied("Only a verified representative of a verified university can delete a published announcement.")
        instance.delete()

    @extend_schema(request=None, responses={200: UniversityAnnouncementSerializer})
    @action(detail=True, methods=("post",), permission_classes=(permissions.IsAuthenticated, IsUniversityRepresentative), url_path="publish")
    @transaction.atomic
    def publish(self, request, pk=None):
        if not IsVerifiedUniversityRepresentative().has_permission(request, self):
            raise PermissionDenied("A verified university representative is required to publish announcements.")
        item = self.get_object()
        if item.status != UniversityAnnouncement.Status.PUBLISHED:
            item.status = UniversityAnnouncement.Status.PUBLISHED
            item.published_at = timezone.now()
            item.save(update_fields=("status", "published_at", "updated_at"))
            from notifications.services import notify_university_students
            notify_university_students(
                item.university,
                category="UNIVERSITY_ANNOUNCEMENT",
                title="New university announcement",
                message=item.title,
                target_url=f"/university/announcements/{item.pk}",
                dedupe_key=f"university-announcement:{item.pk}",
            )
        return Response(self.get_serializer(item).data)


class UniversityRepresentativeList(generics.ListAPIView):
    serializer_class = UniversityRepresentativeSerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversityRepresentative)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityRepresentative.objects.none()
        return UniversityRepresentative.objects.filter(university=university_for_user(self.request.user)).select_related("user", "university")


class AdminUniversityRepresentativeList(generics.ListAPIView):
    serializer_class = UniversityRepresentativeSerializer
    permission_classes = (permissions.IsAdminUser,)

    def get_queryset(self):
        qs = UniversityRepresentative.objects.select_related("user", "university")
        status_filter = self.request.query_params.get("status")
        return qs.filter(status=status_filter) if status_filter else qs


class AdminReviewUniversityRepresentative(APIView):
    permission_classes = (permissions.IsAdminUser,)
    serializer_class = RepresentativeReviewSerializer

    @extend_schema(request=RepresentativeReviewSerializer, responses={200: UniversityRepresentativeSerializer})
    def patch(self, request, pk):
        representative = get_object_or_404(UniversityRepresentative.objects.select_related("user", "university"), pk=pk)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        representative.status = serializer.validated_data["status"]
        representative.review_note = serializer.validated_data.get("review_note", "")
        representative.verified_by = request.user
        representative.verified_at = timezone.now() if representative.status == UniversityRepresentative.Status.VERIFIED else None
        representative.save(update_fields=("status", "review_note", "verified_by", "verified_at"))
        return Response(UniversityRepresentativeSerializer(representative).data)


class AdminVerifyUniversity(APIView):
    permission_classes = (permissions.IsAdminUser,)
    serializer_class = UniversityVerificationSerializer

    @extend_schema(request=UniversityVerificationSerializer, responses={200: UniversitySerializer})
    def patch(self, request, pk):
        university = get_object_or_404(UniversityProfile, pk=pk)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        university.verified = serializer.validated_data["verified"]
        university.save(update_fields=("verified", "updated_at"))
        return Response(UniversitySerializer(university).data)


class CompanyDashboard(APIView):
    permission_classes = (permissions.IsAuthenticated, IsCompany)
    serializer_class = CompanyDashboardSerializer

    def get(self, request):
        offers = Opportunity.objects.filter(company__user=request.user)
        active_offers = offers.filter(status=Opportunity.Status.PUBLISHED, application_deadline__gte=timezone.now())
        applications = Application.objects.filter(opportunity__company__user=request.user).select_related("student__user", "opportunity")
        counts = {item["status"]: item["count"] for item in applications.values("status").annotate(count=Count("id"))}
        nearing = offers.filter(status=Opportunity.Status.PUBLISHED, application_deadline__gte=timezone.now(), application_deadline__lte=timezone.now() + timedelta(days=14))[:5]
        return Response({
            "active_offers": OpportunitySerializer(active_offers, many=True).data,
            "total_applicants": applications.count(),
            "applicants_by_status": counts,
            "recent_applications": ApplicationSerializer(applications.order_by("-submitted_at")[:5], many=True).data,
            "offers_nearing_deadline": OpportunitySerializer(nearing, many=True).data,
        })


class UniversityDashboard(APIView):
    permission_classes = (permissions.IsAuthenticated, IsUniversityRepresentative)
    serializer_class = UniversityDashboardSerializer

    def get(self, request):
        university = get_object_or_404(UniversityProfile, pk=university_for_user(request.user).pk)
        consented_placements = Placement.objects.filter(
            university=university,
            student__consents__university=university,
            student__consents__scope=PlacementConsent.Scope.PLACEMENT,
            student__consents__granted=True,
        ).distinct()
        partners = UniversityCompanyPartnership.objects.filter(university=university, active=True).select_related("company")
        recommendations = UniversityOpportunityRecommendation.objects.filter(university=university).select_related("opportunity", "opportunity__company")
        return Response({
            "recommended_opportunities": OpportunitySerializer([item.opportunity for item in recommendations if item.opportunity.is_open], many=True).data,
            "partner_companies": PartnerCompanySerializer(partners, many=True).data,
            "placement_summaries": {
                "total": consented_placements.count(),
                "in_progress": consented_placements.filter(status=Placement.Status.IN_PROGRESS).count(),
                "completed": consented_placements.filter(status=Placement.Status.COMPLETED).count(),
            },
            "consent_summary": {
                "granted": PlacementConsent.objects.filter(university=university, granted=True).count(),
                "revoked": PlacementConsent.objects.filter(university=university, granted=False).count(),
            },
        })
