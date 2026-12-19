from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models


def validate_cv_size(file):
    if file.size > 10 * 1024 * 1024:
        raise ValidationError("CV files must be 10 MB or smaller.")


def validate_image_size(file):
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("Images must be 5 MB or smaller.")


class StudentProfile(models.Model):
    class Visibility(models.TextChoices):
        PRIVATE = "PRIVATE", "Private"
        UNIVERSITY = "UNIVERSITY", "University only"
        PUBLIC = "PUBLIC", "Public"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile")
    picture = models.ImageField(upload_to="students/pictures/", blank=True, validators=[validate_image_size])
    phone = models.CharField(max_length=32, blank=True)
    country = models.ForeignKey("taxonomy.Country", on_delete=models.PROTECT, null=True, blank=True, related_name="students")
    country_name = models.CharField(max_length=120, blank=True)
    city = models.CharField(max_length=120, blank=True)
    university = models.ForeignKey("organizations.UniversityProfile", on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    university_name = models.CharField(max_length=200, blank=True)
    degree_level = models.ForeignKey("taxonomy.DegreeLevel", on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    degree_level_name = models.CharField(max_length=120, blank=True)
    specialty = models.ForeignKey("taxonomy.Specialty", on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    specialty_name = models.CharField(max_length=120, blank=True)
    academic_year = models.CharField(max_length=40, blank=True)
    graduation_year = models.PositiveSmallIntegerField(null=True, blank=True)
    skills = models.ManyToManyField("taxonomy.Skill", blank=True, related_name="students")
    languages = models.ManyToManyField("taxonomy.Language", blank=True, related_name="students")
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    cv = models.FileField(
        upload_to="students/cvs/", blank=True,
        validators=[FileExtensionValidator(["pdf"]), validate_cv_size],
    )
    visibility = models.CharField(max_length=12, choices=Visibility.choices, default=Visibility.PRIVATE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Student profile: {self.user.email}"


class StudentProject(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="projects")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    url = models.URLField(blank=True)
    started_on = models.DateField(null=True, blank=True)
    completed_on = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title


class StudentExperience(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="experiences")
    title = models.CharField(max_length=200)
    organization_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    started_on = models.DateField(null=True, blank=True)
    ended_on = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ("-started_on", "-id")

    def __str__(self):
        return f"{self.title} — {self.organization_name}"
