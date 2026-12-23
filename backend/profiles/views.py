from datetime import timedelta
from django.db.models import Count
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.exceptions import NotFound
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsStudent
from organizations.models import UniversityAnnouncement
from opportunities.models import UniversityOpportunityRepost
from opportunities.serializers import UniversityOpportunityRepostSerializer
from organizations.serializers import UniversityAnnouncementSerializer
from applications.models import Application
from applications.serializers import ApplicationSerializer
from opportunities.models import Opportunity, SavedOpportunity, UniversityOpportunityRecommendation
from opportunities.serializers import OpportunitySerializer, SavedOpportunitySerializer
from opportunities.views import SavedOpportunityDelete, SavedOpportunityListCreate
from .models import StudentExperience, StudentProfile, StudentProject
from .serializers import StudentExperienceSerializer, StudentProfileSerializer, StudentProjectSerializer
from .dashboard_serializers import StudentDashboardSerializer


class StudentMe(generics.RetrieveUpdateAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_object(self):
        try:
            return StudentProfile.objects.get(user=self.request.user)
        except StudentProfile.DoesNotExist as exc:
            raise NotFound("Create a student profile to continue.") from exc


class StudentCVUpload(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)
    serializer_class = StudentProfileSerializer
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        profile = StudentProfile.objects.get(user=request.user)
        serializer = StudentProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"cv": serializer.data["cv"]}, status=status.HTTP_200_OK)


class StudentApplications(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Application.objects.none()
        return Application.objects.filter(student__user=self.request.user).select_related("opportunity", "student__user")


class StudentUniversityAnnouncements(generics.ListAPIView):
    serializer_class = UniversityAnnouncementSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityAnnouncement.objects.none()
        try:
            university_id = self.request.user.student_profile.university_id
        except StudentProfile.DoesNotExist:
            return UniversityAnnouncement.objects.none()
        if university_id is None:
            return UniversityAnnouncement.objects.none()
        return UniversityAnnouncement.objects.filter(
            university_id=university_id, status=UniversityAnnouncement.Status.PUBLISHED
        ).select_related("university", "author")


class StudentUniversityReposts(generics.ListAPIView):
    serializer_class = UniversityOpportunityRepostSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityOpportunityRepost.objects.none()
        try:
            university_id = self.request.user.student_profile.university_id
        except StudentProfile.DoesNotExist:
            return UniversityOpportunityRepost.objects.none()
        if university_id is None:
            return UniversityOpportunityRepost.objects.none()
        return UniversityOpportunityRepost.objects.filter(university_id=university_id).select_related(
            "university", "opportunity", "opportunity__company", "opportunity__country", "reposted_by"
        )


class StudentDashboard(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)
    serializer_class = StudentDashboardSerializer

    def get(self, request):
        profile = StudentProfile.objects.get(user=request.user)
        applications = Application.objects.filter(student=profile).select_related("opportunity", "student__user")
        counts = {item["status"]: item["count"] for item in applications.values("status").annotate(count=Count("id"))}
        now = timezone.now()
        deadlines = Opportunity.objects.filter(
            status=Opportunity.Status.PUBLISHED,
            application_deadline__gte=now,
            application_deadline__lte=now + timedelta(days=14),
        ).order_by("application_deadline")[:5]
        recommended_ids = UniversityOpportunityRecommendation.objects.filter(university=profile.university).values_list("opportunity_id", flat=True) if profile.university_id else []
        recommended = Opportunity.objects.filter(pk__in=recommended_ids, status=Opportunity.Status.PUBLISHED, application_deadline__gte=now)[:5]
        completed = sum(bool(value) for value in (
            profile.picture,
            profile.phone,
            profile.country_id or profile.country_name,
            profile.university_id or profile.university_name,
            profile.degree_level_id or profile.degree_level_name,
            profile.specialty_id or profile.specialty_name,
            profile.cv,
        ))
        return Response({
            "application_counts": counts,
            "saved_count": SavedOpportunity.objects.filter(student=profile).count(),
            "recent_applications": ApplicationSerializer(applications[:5], many=True).data,
            "saved_opportunities": SavedOpportunitySerializer(SavedOpportunity.objects.filter(student=profile).select_related("opportunity", "opportunity__company")[:5], many=True).data,
            "recommended_opportunities": OpportunitySerializer(recommended, many=True).data,
            "upcoming_deadlines": OpportunitySerializer(deadlines, many=True).data,
            "profile_completion": round(completed * 100 / 7),
        })


class OwnedProfileChildMixin:
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.model.objects.none()
        return self.model.objects.filter(student__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(student=StudentProfile.objects.get(user=self.request.user))


class StudentProjectListCreate(OwnedProfileChildMixin, generics.ListCreateAPIView):
    model = StudentProject
    serializer_class = StudentProjectSerializer


class StudentProjectDetail(OwnedProfileChildMixin, generics.RetrieveUpdateDestroyAPIView):
    model = StudentProject
    serializer_class = StudentProjectSerializer


class StudentExperienceListCreate(OwnedProfileChildMixin, generics.ListCreateAPIView):
    model = StudentExperience
    serializer_class = StudentExperienceSerializer


class StudentExperienceDetail(OwnedProfileChildMixin, generics.RetrieveUpdateDestroyAPIView):
    model = StudentExperience
    serializer_class = StudentExperienceSerializer
