from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsCompany, IsStudent
from notifications.models import Notification
from .models import Application, ApplicationStatusHistory
from .serializers import ApplicationCreateSerializer, ApplicationSerializer, ApplicationStatusSerializer


class StudentApplicationList(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def get_queryset(self):
        return Application.objects.filter(student__user=self.request.user).select_related("opportunity", "student__user").prefetch_related("documents")


class ApplicationDetail(generics.RetrieveAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        if self.request.user.role == "STUDENT":
            return Application.objects.filter(student__user=self.request.user)
        if self.request.user.role == "COMPANY":
            return Application.objects.filter(opportunity__company__user=self.request.user)
        return Application.objects.none()


class CompanyApplicants(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = (permissions.IsAuthenticated, IsCompany)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Application.objects.none()
        qs = Application.objects.filter(opportunity__company__user=self.request.user).select_related("student__user", "opportunity")
        offer_id = self.request.query_params.get("opportunity")
        return qs.filter(opportunity_id=offer_id) if offer_id else qs


class ChangeApplicationStatus(APIView):
    permission_classes = (permissions.IsAuthenticated, IsCompany)
    serializer_class = ApplicationStatusSerializer
    allowed_transitions = {
        Application.Status.SUBMITTED: {Application.Status.UNDER_REVIEW, Application.Status.WITHDRAWN},
        Application.Status.UNDER_REVIEW: {Application.Status.SHORTLISTED, Application.Status.INTERVIEW, Application.Status.ACCEPTED, Application.Status.REJECTED},
        Application.Status.SHORTLISTED: {Application.Status.INTERVIEW, Application.Status.ACCEPTED, Application.Status.REJECTED},
        Application.Status.INTERVIEW: {Application.Status.ACCEPTED, Application.Status.REJECTED},
    }

    @transaction.atomic
    def patch(self, request, pk):
        application = get_object_or_404(Application, pk=pk, opportunity__company__user=request.user)
        serializer = ApplicationStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        if new_status not in self.allowed_transitions.get(application.status, set()):
            raise ValidationError({"status": "This status transition is not allowed."})
        old_status = application.status
        application.status = new_status
        application.save(update_fields=("status", "updated_at"))
        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status=old_status,
            new_status=new_status,
            changed_by=request.user,
            note=serializer.validated_data.get("note", ""),
        )
        Notification.objects.get_or_create(
            user=application.student.user,
            category="APPLICATION",
            target_url=f"/applications/{application.pk}/",
            dedupe_key=f"application-status:{application.pk}:{new_status}",
            defaults={
                "title": "Application status updated",
                "message": f"Your application for {application.opportunity.title} is now {application.get_status_display()}.",
            },
        )
        return Response(ApplicationSerializer(application).data)


class WithdrawApplication(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)
    serializer_class = ApplicationSerializer

    @transaction.atomic
    def post(self, request, pk):
        application = get_object_or_404(Application, pk=pk, student__user=request.user)
        if application.status in (Application.Status.ACCEPTED, Application.Status.REJECTED, Application.Status.WITHDRAWN):
            raise ValidationError({"status": "This application can no longer be withdrawn."})
        old_status = application.status
        application.status = Application.Status.WITHDRAWN
        application.save(update_fields=("status", "updated_at"))
        ApplicationStatusHistory.objects.create(application=application, previous_status=old_status, new_status=application.status, changed_by=request.user)
        Notification.objects.create(
            user=application.opportunity.company.user,
            title="Application withdrawn",
            message=f"A student withdrew their application for {application.opportunity.title}.",
            category="APPLICATION",
            target_url=f"/applications/{application.pk}/",
            dedupe_key=f"application-withdrawn:{application.pk}",
        )
        return Response(ApplicationSerializer(application).data, status=status.HTTP_200_OK)
