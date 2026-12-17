from rest_framework import serializers
from .models import CompanyProfile, UniversityCompanyPartnership, UniversityProfile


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
