from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models


def validate_document_size(file):
    if file.size > 10 * 1024 * 1024:
        raise ValidationError("Application documents must be 10 MB or smaller.")


class Application(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under review"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"
        INTERVIEW = "INTERVIEW", "Interview"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    student = models.ForeignKey("profiles.StudentProfile", on_delete=models.CASCADE, related_name="applications")
    opportunity = models.ForeignKey("opportunities.Opportunity", on_delete=models.CASCADE, related_name="applications")
    submitted_at = models.DateTimeField(auto_now_add=True)
    cover_letter = models.TextField(blank=True)
    submitted_cv = models.FileField(
        upload_to="applications/cvs/", blank=True,
        validators=[FileExtensionValidator(["pdf"]), validate_document_size],
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.SUBMITTED, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-submitted_at",)
        constraints = [models.UniqueConstraint(fields=("student", "opportunity"), name="unique_application_per_student_opportunity")]
        indexes = [models.Index(fields=("opportunity", "status"), name="application_offer_status_idx")]

    def __str__(self):
        return f"{self.student} → {self.opportunity}"


class ApplicationDocument(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="documents")
    label = models.CharField(max_length=120)
    file = models.FileField(
        upload_to="applications/documents/",
        validators=[FileExtensionValidator(["pdf", "doc", "docx"]), validate_document_size],
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.label} ({self.application_id})"


class ApplicationStatusHistory(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="status_history")
    previous_status = models.CharField(max_length=16, choices=Application.Status.choices, blank=True)
    new_status = models.CharField(max_length=16, choices=Application.Status.choices)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="application_status_changes")
    note = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ("changed_at",)
