from django.conf import settings
from django.db import models


class Placement(models.Model):
    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        IN_PROGRESS = "IN_PROGRESS", "In progress"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    student = models.ForeignKey("profiles.StudentProfile", on_delete=models.PROTECT, related_name="placements")
    university = models.ForeignKey("organizations.UniversityProfile", on_delete=models.PROTECT, related_name="placements")
    company = models.ForeignKey("organizations.CompanyProfile", on_delete=models.PROTECT, related_name="placements")
    opportunity = models.ForeignKey("opportunities.Opportunity", on_delete=models.SET_NULL, null=True, blank=True, related_name="placements")
    title = models.CharField(max_length=200)
    starts_on = models.DateField()
    ends_on = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PLANNED)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-starts_on",)

    def clean(self):
        super().clean()
        if self.ends_on and self.starts_on and self.ends_on < self.starts_on:
            raise ValidationError({"ends_on": "Placement end date must be on or after its start date."})

    def __str__(self):
        return f"{self.title} — {self.student}"


class PlacementConsent(models.Model):
    class Scope(models.TextChoices):
        PROFILE = "PROFILE", "Profile information"
        APPLICATION = "APPLICATION", "Application information"
        PLACEMENT = "PLACEMENT", "Placement information"

    student = models.ForeignKey("profiles.StudentProfile", on_delete=models.CASCADE, related_name="consents")
    university = models.ForeignKey("organizations.UniversityProfile", on_delete=models.CASCADE, related_name="student_consents")
    scope = models.CharField(max_length=16, choices=Scope.choices)
    granted = models.BooleanField(default=False)
    policy_version = models.CharField(max_length=40)
    granted_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("student", "university", "scope"), name="unique_student_university_consent_scope")]

    def __str__(self):
        return f"{self.scope} consent for {self.student} → {self.university}"


class ConsentHistory(models.Model):
    consent = models.ForeignKey(PlacementConsent, on_delete=models.CASCADE, related_name="history")
    granted = models.BooleanField()
    changed_at = models.DateTimeField(auto_now_add=True)
    policy_version = models.CharField(max_length=40)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ("changed_at",)
