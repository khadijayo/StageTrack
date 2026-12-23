from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Opportunity(models.Model):
    class Type(models.TextChoices):
        INTERNSHIP = "INTERNSHIP", "Internship"
        PFE = "PFE", "Final-year project"
        SUMMER_INTERNSHIP = "SUMMER_INTERNSHIP", "Summer internship"

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        CLOSED = "CLOSED", "Closed"

    class ApplicantScope(models.TextChoices):
        LOCAL = "LOCAL", "Local"
        INTERNATIONAL = "INTERNATIONAL", "International"
        BOTH = "BOTH", "Local and international"

    class WorkArrangement(models.TextChoices):
        ON_SITE = "ON_SITE", "On site"
        REMOTE = "REMOTE", "Remote"
        HYBRID = "HYBRID", "Hybrid"

    title = models.CharField(max_length=200)
    company = models.ForeignKey("organizations.CompanyProfile", on_delete=models.CASCADE, related_name="opportunities")
    description = models.TextField()
    opportunity_type = models.CharField(max_length=20, choices=Type.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT, db_index=True)
    responsibilities = models.TextField(blank=True)
    required_qualifications = models.TextField(blank=True)
    required_skills = models.ManyToManyField("taxonomy.Skill", blank=True, related_name="opportunities")
    degree_requirements = models.ManyToManyField("taxonomy.DegreeLevel", blank=True, related_name="opportunities")
    specialty_requirements = models.ManyToManyField("taxonomy.Specialty", blank=True, related_name="opportunities")
    eligible_universities = models.ManyToManyField("organizations.UniversityProfile", blank=True, related_name="eligible_opportunities")
    eligible_countries = models.ManyToManyField("taxonomy.Country", blank=True, related_name="eligible_opportunities")
    applicant_scope = models.CharField(max_length=15, choices=ApplicantScope.choices, default=ApplicantScope.BOTH)
    work_arrangement = models.CharField(max_length=10, choices=WorkArrangement.choices, default=WorkArrangement.ON_SITE)
    city = models.CharField(max_length=120, blank=True)
    country = models.ForeignKey("taxonomy.Country", on_delete=models.PROTECT, related_name="opportunities")
    required_languages = models.ManyToManyField("taxonomy.Language", blank=True, related_name="opportunities")
    required_documents = models.JSONField(default=list, blank=True, help_text="Document labels required from applicants")
    positions = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1)])
    duration_weeks = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    start_date = models.DateField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    application_deadline = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-published_at", "-created_at")
        indexes = [models.Index(fields=("status", "application_deadline"), name="opp_status_deadline_idx")]

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        return self.status == self.Status.PUBLISHED and self.application_deadline >= timezone.now()


class SavedOpportunity(models.Model):
    student = models.ForeignKey("profiles.StudentProfile", on_delete=models.CASCADE, related_name="saved_opportunities")
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name="saved_by")
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-saved_at",)
        constraints = [models.UniqueConstraint(fields=("student", "opportunity"), name="unique_saved_opportunity_per_student")]


class UniversityOpportunityRecommendation(models.Model):
    university = models.ForeignKey("organizations.UniversityProfile", on_delete=models.CASCADE, related_name="opportunity_recommendations")
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name="university_recommendations")
    recommended_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_opportunity_recommendations")
    note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [models.UniqueConstraint(fields=("university", "opportunity"), name="unique_university_opportunity_recommendation")]


class UniversityOpportunityValidation(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    university = models.ForeignKey("organizations.UniversityProfile", on_delete=models.CASCADE, related_name="opportunity_validations")
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name="university_validations")
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="requested_university_validations")
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_university_validations")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    comment = models.CharField(max_length=500, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-requested_at",)
        constraints = [models.UniqueConstraint(fields=("university", "opportunity"), name="unique_university_opportunity_validation")]
        indexes = [models.Index(fields=("university", "status", "requested_at"), name="uni_validation_queue_idx")]

    def __str__(self):
        return f"{self.university.name}: {self.opportunity.title} ({self.status})"


class UniversityOpportunityRepost(models.Model):
    university = models.ForeignKey("organizations.UniversityProfile", on_delete=models.CASCADE, related_name="opportunity_reposts")
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name="university_reposts")
    reposted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_university_reposts")
    reposted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-reposted_at",)
        constraints = [models.UniqueConstraint(fields=("university", "opportunity"), name="unique_university_opportunity_repost")]
        indexes = [models.Index(fields=("university", "reposted_at"), name="uni_repost_date_idx")]

    def __str__(self):
        return f"{self.university.name} reposted {self.opportunity.title}"
