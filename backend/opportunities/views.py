from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters import rest_framework as filters
from rest_framework import generics, permissions, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from accounts.permissions import IsCompany, IsStudent, IsUniversity, IsVerifiedUniversityRepresentative, university_for_user
from applications.serializers import ApplicationCreateSerializer
from notifications.services import notify_students_of_matching_opportunity
from organizations.models import CompanyProfile, UniversityProfile
from profiles.models import StudentProfile
from .models import (Opportunity, SavedOpportunity, UniversityOpportunityRecommendation,
    UniversityOpportunityRepost, UniversityOpportunityValidation)
from .serializers import (EligibilityResultSerializer, OpportunitySerializer, SavedOpportunitySerializer,
    SkillMatchResultSerializer, UniversityOpportunityRepostSerializer,
    UniversityOpportunityValidationDecisionSerializer, UniversityOpportunityValidationRequestSerializer,
    UniversityOpportunityValidationSerializer, UniversityRecommendationSerializer)
from .services import calculate_skill_match, check_eligibility


class OpportunityFilter(filters.FilterSet):
    city = filters.CharFilter(field_name="city", lookup_expr="icontains")
    duration_min = filters.NumberFilter(field_name="duration_weeks", lookup_expr="gte")
    duration_max = filters.NumberFilter(field_name="duration_weeks", lookup_expr="lte")
    published_after = filters.IsoDateTimeFilter(field_name="published_at", lookup_expr="gte")
    published_before = filters.IsoDateTimeFilter(field_name="published_at", lookup_expr="lte")

    class Meta:
        model = Opportunity
        fields = ("opportunity_type", "work_arrangement", "applicant_scope", "country", "company", "required_skills", "degree_requirements", "specialty_requirements")


class PublicOpportunityList(generics.ListAPIView):
    serializer_class = OpportunitySerializer
    permission_classes = (permissions.AllowAny,)
    search_fields = ("title", "description", "company__name", "city")
    filterset_class = OpportunityFilter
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
            for validation in offer.university_validations.filter(status=UniversityOpportunityValidation.Status.APPROVED).select_related("university"):
                from notifications.services import notify_university_students
                notify_university_students(
                    validation.university,
                    category="UNIVERSITY_VALIDATION",
                    title="A university-validated opportunity is open",
                    message=offer.title,
                    target_url=f"/opportunities/{offer.pk}",
                    dedupe_key=f"university-validation:{validation.pk}",
                )

    @extend_schema(request=UniversityOpportunityValidationRequestSerializer, responses={201: UniversityOpportunityValidationSerializer})
    @action(detail=True, methods=("post",), url_path="university-validations")
    @transaction.atomic
    def request_university_validation(self, request, pk=None):
        opportunity = self.get_object()
        serializer = UniversityOpportunityValidationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        university = serializer.validated_data["university"]
        try:
            validation = UniversityOpportunityValidation.objects.create(
                university=university,
                opportunity=opportunity,
                requested_by=request.user,
            )
        except IntegrityError as exc:
            raise ValidationError({"detail": "This opportunity has already been submitted to that university."}) from exc
        return Response(UniversityOpportunityValidationSerializer(validation).data, status=status.HTTP_201_CREATED)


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
    permission_classes = (permissions.IsAuthenticated, IsVerifiedUniversityRepresentative)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityOpportunityRecommendation.objects.none()
        return UniversityOpportunityRecommendation.objects.filter(university=university_for_user(self.request.user)).select_related("opportunity", "opportunity__company", "opportunity__country")

    def perform_create(self, serializer):
        university = university_for_user(self.request.user)
        opportunity = serializer.validated_data["opportunity"]
        if opportunity.status != Opportunity.Status.PUBLISHED:
            raise ValidationError("Universities can recommend published opportunities only.")
        serializer.save(university=university, recommended_by=self.request.user)


class UniversityValidationList(generics.ListAPIView):
    serializer_class = UniversityOpportunityValidationSerializer
    permission_classes = (permissions.IsAuthenticated, IsVerifiedUniversityRepresentative)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityOpportunityValidation.objects.none()
        qs = UniversityOpportunityValidation.objects.filter(university=university_for_user(self.request.user)).select_related(
            "university", "opportunity", "opportunity__company", "opportunity__country", "requested_by", "reviewed_by"
        )
        status_filter = self.request.query_params.get("status")
        return qs.filter(status=status_filter) if status_filter else qs


class UniversityValidationDecision(APIView):
    permission_classes = (permissions.IsAuthenticated, IsVerifiedUniversityRepresentative)
    serializer_class = UniversityOpportunityValidationDecisionSerializer

    @extend_schema(request=UniversityOpportunityValidationDecisionSerializer, responses={200: UniversityOpportunityValidationSerializer})
    @transaction.atomic
    def patch(self, request, pk):
        validation = get_object_or_404(
            UniversityOpportunityValidation.objects.select_related("university", "opportunity", "opportunity__company"),
            pk=pk,
            university=university_for_user(request.user),
        )
        if validation.status != UniversityOpportunityValidation.Status.PENDING:
            raise ValidationError({"status": "This validation request has already been reviewed."})
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        comment = serializer.validated_data.get("comment", "")
        if new_status == UniversityOpportunityValidation.Status.REJECTED and not comment.strip():
            raise ValidationError({"comment": "A reason is required when rejecting an opportunity."})
        validation.status = new_status
        validation.comment = comment
        validation.reviewed_by = request.user
        validation.reviewed_at = timezone.now()
        validation.save(update_fields=("status", "comment", "reviewed_by", "reviewed_at"))
        if new_status == UniversityOpportunityValidation.Status.APPROVED and validation.opportunity.is_open:
            from notifications.services import notify_university_students
            notify_university_students(
                validation.university,
                category="UNIVERSITY_VALIDATION",
                title="A university-validated opportunity is open",
                message=validation.opportunity.title,
                target_url=f"/opportunities/{validation.opportunity_id}",
                dedupe_key=f"university-validation:{validation.pk}",
            )
        return Response(UniversityOpportunityValidationSerializer(validation).data)


class UniversityRepostListCreate(generics.ListCreateAPIView):
    serializer_class = UniversityOpportunityRepostSerializer
    permission_classes = (permissions.IsAuthenticated, IsVerifiedUniversityRepresentative)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UniversityOpportunityRepost.objects.none()
        return UniversityOpportunityRepost.objects.filter(university=university_for_user(self.request.user)).select_related(
            "university", "opportunity", "opportunity__company", "opportunity__country", "reposted_by"
        )

    @transaction.atomic
    def perform_create(self, serializer):
        university = university_for_user(self.request.user)
        opportunity = serializer.validated_data["opportunity"]
        if not opportunity.is_open:
            raise ValidationError({"opportunity": "Only currently open opportunities can be reposted."})
        try:
            repost = serializer.save(university=university, reposted_by=self.request.user)
        except IntegrityError as exc:
            raise ValidationError({"opportunity": "This opportunity is already reposted by your university."}) from exc
        from notifications.services import notify_university_students
        notify_university_students(
            university,
            category="UNIVERSITY_REPOST",
            title="Your university shared an opportunity",
            message=opportunity.title,
            target_url=f"/opportunities/{opportunity.pk}",
            dedupe_key=f"university-repost:{repost.pk}",
        )


class UniversityRepostDelete(generics.DestroyAPIView):
    serializer_class = UniversityOpportunityRepostSerializer
    permission_classes = (permissions.IsAuthenticated, IsVerifiedUniversityRepresentative)

    def get_queryset(self):
        return UniversityOpportunityRepost.objects.filter(university=university_for_user(self.request.user))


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
