from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from accounts.permissions import IsCompany, IsStudent, IsUniversity
from applications.serializers import ApplicationCreateSerializer
from notifications.services import notify_students_of_matching_opportunity
from organizations.models import CompanyProfile, UniversityProfile
from profiles.models import StudentProfile
from .models import Opportunity, SavedOpportunity, UniversityOpportunityRecommendation
from .serializers import EligibilityResultSerializer, OpportunitySerializer, SavedOpportunitySerializer, SkillMatchResultSerializer, UniversityRecommendationSerializer
from .services import calculate_skill_match, check_eligibility


class PublicOpportunityList(generics.ListAPIView):
    serializer_class = OpportunitySerializer
    permission_classes = (permissions.AllowAny,)
    search_fields = ("title", "description", "company__name", "city")
    filterset_fields = ("opportunity_type", "work_arrangement", "applicant_scope", "country", "required_skills", "degree_requirements", "specialty_requirements")
    ordering_fields = ("published_at", "application_deadline", "title")

    def get_queryset(self):
        return Opportunity.objects.filter(status=Opportunity.Status.PUBLISHED, application_deadline__gte=timezone.now()).select_related("company", "country").prefetch_related("required_skills")


class PublicOpportunityDetail(generics.RetrieveAPIView):
    serializer_class = OpportunitySerializer
    permission_classes = (permissions.AllowAny,)

    def get_queryset(self):
        return Opportunity.objects.filter(status=Opportunity.Status.PUBLISHED, application_deadline__gte=timezone.now()).select_related("company", "country").prefetch_related("required_skills", "degree_requirements", "specialty_requirements")


class CompanyOpportunityViewSet(viewsets.ModelViewSet):
    serializer_class = OpportunitySerializer
    permission_classes = (permissions.IsAuthenticated, IsCompany)
    queryset = Opportunity.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.queryset
        return Opportunity.objects.filter(company__user=self.request.user).select_related("company", "country")

    def perform_create(self, serializer):
        company = get_object_or_404(CompanyProfile, user=self.request.user)
        offer = serializer.save(company=company)
        if offer.status == Opportunity.Status.PUBLISHED:
            offer.published_at = timezone.now()
            offer.save(update_fields=("published_at",))
            notify_students_of_matching_opportunity(offer)

    def perform_update(self, serializer):
        was_published = serializer.instance.status == Opportunity.Status.PUBLISHED
        if serializer.validated_data.get("status") == Opportunity.Status.PUBLISHED:
            offer = serializer.save(published_at=timezone.now())
        else:
            offer = serializer.save()
        if offer.status == Opportunity.Status.PUBLISHED and not was_published:
            notify_students_of_matching_opportunity(offer)


class EligibilityView(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    @extend_schema(responses=EligibilityResultSerializer)

    def get(self, request, pk):
        student = get_object_or_404(StudentProfile, user=request.user)
        opportunity = get_object_or_404(Opportunity, pk=pk)
        return Response(check_eligibility(student, opportunity))


class SkillMatchView(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    @extend_schema(responses=SkillMatchResultSerializer)

    def get(self, request, pk):
        student = get_object_or_404(StudentProfile, user=request.user)
        opportunity = get_object_or_404(Opportunity, pk=pk)
        return Response(calculate_skill_match(student, opportunity))


class ApplyToOpportunityView(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    @extend_schema(request=ApplicationCreateSerializer, responses={201: ApplicationCreateSerializer})
    def post(self, request, pk):
        student = get_object_or_404(StudentProfile, user=request.user)
        opportunity = get_object_or_404(Opportunity, pk=pk)
        eligibility = check_eligibility(student, opportunity)
        if not eligibility["eligible"]:
            raise ValidationError({"eligibility": eligibility})
        serializer = ApplicationCreateSerializer(data=request.data, context={"request": request, "student": student, "opportunity": opportunity})
        serializer.is_valid(raise_exception=True)
        try:
            application = serializer.save()
        except IntegrityError as exc:
            raise ValidationError({"detail": "You have already applied to this opportunity."}) from exc
        return Response(serializer.__class__(application).data, status=status.HTTP_201_CREATED)


class UniversityRecommendationListCreate(generics.ListCreateAPIView):
    serializer_class = UniversityRecommendationSerializer
    permission_classes = (permissions.IsAuthenticated, IsUniversity)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityOpportunityRecommendation.objects.none()
        return UniversityOpportunityRecommendation.objects.filter(university__user=self.request.user).select_related("opportunity")

    def perform_create(self, serializer):
        university = get_object_or_404(UniversityProfile, user=self.request.user)
        opportunity = serializer.validated_data["opportunity"]
        if opportunity.status != Opportunity.Status.PUBLISHED:
            raise ValidationError("Universities can recommend published opportunities only.")
        serializer.save(university=university, recommended_by=self.request.user)


class SavedOpportunityListCreate(generics.ListCreateAPIView):
    serializer_class = SavedOpportunitySerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return SavedOpportunity.objects.none()
        return SavedOpportunity.objects.filter(student__user=self.request.user).select_related("opportunity", "opportunity__company")

    def perform_create(self, serializer):
        student = get_object_or_404(StudentProfile, user=self.request.user)
        opportunity = serializer.validated_data["opportunity"]
        if not opportunity.is_open:
            raise ValidationError("Only currently open opportunities can be saved.")
        try:
            serializer.save(student=student)
        except IntegrityError as exc:
            raise ValidationError("This opportunity is already saved.") from exc


class SavedOpportunityDelete(generics.DestroyAPIView):
    serializer_class = SavedOpportunitySerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        return SavedOpportunity.objects.filter(student__user=self.request.user)
