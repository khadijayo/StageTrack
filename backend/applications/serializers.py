from django.db import transaction
from rest_framework import serializers
from opportunities.services import check_eligibility
from notifications.models import Notification
from .models import Application, ApplicationDocument, ApplicationStatusHistory


class ApplicationDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationDocument
        fields = ("id", "label", "file", "uploaded_at")
        read_only_fields = ("id", "uploaded_at")


class ApplicationCreateSerializer(serializers.ModelSerializer):
    documents = ApplicationDocumentSerializer(many=True, required=False)
    opportunity = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Application
        fields = ("id", "opportunity", "cover_letter", "submitted_cv", "documents", "status", "submitted_at", "updated_at")
        read_only_fields = ("id", "status", "submitted_at", "updated_at")

    def validate(self, attrs):
        student = self.context["student"]
        opportunity = self.context["opportunity"]
        if Application.objects.filter(student=student, opportunity=opportunity).exists():
            raise serializers.ValidationError("You have already applied to this opportunity.")
        availability = check_eligibility(student, opportunity)
        if not availability["eligible"]:
            raise serializers.ValidationError({"opportunity": availability["reasons"]})
        required_labels = {str(label).strip().casefold() for label in opportunity.required_documents if str(label).strip()}
        provided_labels = {document["label"].strip().casefold() for document in attrs.get("documents", [])}
        has_cv = bool(attrs.get("submitted_cv") or student.cv)
        missing = []
        for label in required_labels:
            if label in {"cv", "resume", "résumé"}:
                if not has_cv:
                    missing.append(label)
            elif label not in provided_labels:
                missing.append(label)
        if missing:
            raise serializers.ValidationError({"documents": [f"Required documents missing: {', '.join(sorted(missing))}."]})
        attrs.pop("opportunity", None)
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        documents = validated_data.pop("documents", [])
        if not validated_data.get("submitted_cv") and self.context["student"].cv:
            validated_data["submitted_cv"] = self.context["student"].cv
        application = Application.objects.create(
            student=self.context["student"],
            opportunity=self.context["opportunity"],
            **validated_data,
        )
        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status="",
            new_status=application.status,
            changed_by=application.student.user,
        )
        for document in documents:
            ApplicationDocument.objects.create(application=application, **document)
        Notification.objects.create(
            user=application.opportunity.company.user,
            title="New application received",
            message=f"A student applied for {application.opportunity.title}.",
            category="APPLICATION",
            target_url=f"/applications/{application.pk}/",
            dedupe_key=f"application-received:{application.pk}",
        )
        return application


class ApplicationSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    opportunity_title = serializers.CharField(source="opportunity.title", read_only=True)
    documents = ApplicationDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = ("id", "student_name", "opportunity", "opportunity_title", "submitted_at", "cover_letter", "submitted_cv", "documents", "status", "updated_at")
        read_only_fields = fields

    def get_student_name(self, obj) -> str:
        return obj.student.user.get_full_name()


class ApplicationStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Application.Status.choices)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True)

