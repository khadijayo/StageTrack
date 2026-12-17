from django.conf import settings
from django.core.validators import URLValidator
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
