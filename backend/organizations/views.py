from datetime import timedelta
from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsCompany, IsUniversity
from applications.models import Application
from applications.serializers import ApplicationSerializer
from opportunities.models import Opportunity, UniversityOpportunityRecommendation
from opportunities.serializers import OpportunitySerializer
from placements.models import Placement, PlacementConsent
from .models import CompanyProfile, UniversityCompanyPartnership, UniversityProfile
from .serializers import CompanySerializer, PartnerCompanySerializer, UniversitySerializer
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
    permission_classes = (permissions.IsAuthenticated, IsUniversity)

    def get_object(self):
        return UniversityProfile.objects.get(user=self.request.user)


class UniversityPartnerCompanies(generics.ListAPIView):
    serializer_class = PartnerCompanySerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversity)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityCompanyPartnership.objects.none()
        return UniversityCompanyPartnership.objects.filter(university__user=self.request.user, active=True).select_related("company", "company__country")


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
    permission_classes = (permissions.IsAuthenticated, IsUniversity)
    serializer_class = UniversityDashboardSerializer

    def get(self, request):
        university = get_object_or_404(UniversityProfile, user=request.user)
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
