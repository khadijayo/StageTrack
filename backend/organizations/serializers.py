from rest_framework import serializers
from .models import CompanyProfile, UniversityAnnouncement, UniversityCompanyPartnership, UniversityProfile, UniversityRepresentative


class CompanySerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source="country.name", read_only=True)
    industry_name = serializers.CharField(source="industry.name", read_only=True)

    class Meta:
        model = CompanyProfile
        fields = ("id", "name", "logo", "description", "website", "country", "country_name", "city", "industry", "industry_name", "size", "verified")
        read_only_fields = ("verified",)


class UniversitySerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source="country.name", read_only=True)

    class Meta:
        model = UniversityProfile
        fields = ("id", "name", "logo", "description", "website", "country", "country_name", "city", "degrees", "specialties", "verified")
        read_only_fields = ("verified",)


class PartnerCompanySerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source="company.country.name", read_only=True)
    class Meta:
        model = UniversityCompanyPartnership
        fields = ("id", "company", "company_name", "country_name", "agreement_reference", "starts_on", "ends_on", "active")

    company_name = serializers.CharField(source="company.name", read_only=True)


class UniversityRepresentativeSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    university_name = serializers.CharField(source="university.name", read_only=True)

    class Meta:
        model = UniversityRepresentative
        fields = ("id", "email", "full_name", "university", "university_name", "status", "verified_at", "review_note", "created_at")
        read_only_fields = fields


class UniversityAnnouncementSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source="university.name", read_only=True)
    author_name = serializers.CharField(source="author.get_full_name", read_only=True)

    class Meta:
        model = UniversityAnnouncement
        fields = ("id", "university", "university_name", "author", "author_name", "title", "content", "attachment", "status", "published_at", "created_at", "updated_at")
        read_only_fields = ("university", "university_name", "author", "author_name", "status", "published_at", "created_at", "updated_at")


class RepresentativeReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=(UniversityRepresentative.Status.VERIFIED, UniversityRepresentative.Status.REJECTED))
    review_note = serializers.CharField(max_length=500, required=False, allow_blank=True)


class UniversityVerificationSerializer(serializers.Serializer):
    verified = serializers.BooleanField()
