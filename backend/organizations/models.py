from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, URLValidator
from django.db import models


class OrganizationProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    logo = models.ImageField(upload_to="organizations/logos/", blank=True)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True, validators=[URLValidator()])
    country = models.ForeignKey("taxonomy.Country", on_delete=models.PROTECT, related_name="%(class)s_profiles")
    city = models.CharField(max_length=120, blank=True)
    verified = models.BooleanField(default=False)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ("name",)

    def __str__(self):
        return self.name


class CompanyProfile(OrganizationProfile):
    class Size(models.TextChoices):
        MICRO = "MICRO", "1–10"
        SMALL = "SMALL", "11–50"
        MEDIUM = "MEDIUM", "51–250"
        LARGE = "LARGE", "251+"

    industry = models.ForeignKey("taxonomy.Industry", on_delete=models.SET_NULL, null=True, blank=True, related_name="companies")
    size = models.CharField(max_length=10, choices=Size.choices, blank=True)


class UniversityProfile(OrganizationProfile):
    degrees = models.ManyToManyField("taxonomy.DegreeLevel", blank=True, related_name="universities")
    specialties = models.ManyToManyField("taxonomy.Specialty", blank=True, related_name="universities")


class UniversityRepresentative(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending verification"
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="university_representative")
    university = models.ForeignKey(UniversityProfile, on_delete=models.CASCADE, related_name="representatives")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="verified_university_representatives")
    review_note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=("university", "status"), name="uni_rep_status_idx")]

    @property
    def can_manage(self):
        return self.status == self.Status.VERIFIED and self.university.verified

    def __str__(self):
        return f"{self.user.email} — {self.university.name} ({self.status})"


def validate_announcement_attachment(file):
    if file.size > 10 * 1024 * 1024:
        raise ValidationError("Announcement attachments must be 10 MB or smaller.")


class UniversityAnnouncement(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"

    university = models.ForeignKey(UniversityProfile, on_delete=models.CASCADE, related_name="announcements")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="university_announcements")
    title = models.CharField(max_length=200)
    content = models.TextField()
    attachment = models.FileField(
        upload_to="universities/announcements/", blank=True,
        validators=[FileExtensionValidator(["pdf", "png", "jpg", "jpeg", "webp"]), validate_announcement_attachment],
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-published_at", "-created_at")
        indexes = [models.Index(fields=("university", "status", "published_at"), name="uni_announce_pub_idx")]

    def __str__(self):
        return self.title


class UniversityCompanyPartnership(models.Model):
    university = models.ForeignKey(UniversityProfile, on_delete=models.CASCADE, related_name="company_partnerships")
    company = models.ForeignKey(CompanyProfile, on_delete=models.CASCADE, related_name="university_partnerships")
    agreement_reference = models.CharField(max_length=120, blank=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("university", "company"), name="unique_university_company_partnership")]

    def __str__(self):
        return f"{self.university} ↔ {self.company}"
