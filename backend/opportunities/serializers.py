from rest_framework import serializers
from .models import Opportunity, SavedOpportunity, UniversityOpportunityRecommendation


class OpportunitySerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    country_name = serializers.CharField(source="country.name", read_only=True)

    class Meta:
        model = Opportunity
        exclude = ("created_at", "updated_at")
        read_only_fields = ("company", "published_at")


class SavedOpportunitySerializer(serializers.ModelSerializer):
    opportunity_detail = OpportunitySerializer(source="opportunity", read_only=True)

    class Meta:
        model = SavedOpportunity
        fields = ("id", "opportunity", "opportunity_detail", "saved_at")
        read_only_fields = ("saved_at",)


class UniversityRecommendationSerializer(serializers.ModelSerializer):
    opportunity_detail = OpportunitySerializer(source="opportunity", read_only=True)

    class Meta:
        model = UniversityOpportunityRecommendation
        fields = ("id", "opportunity", "opportunity_detail", "note", "created_at")
        read_only_fields = ("created_at",)


class EligibilityResultSerializer(serializers.Serializer):
    eligible = serializers.BooleanField()
    reasons = serializers.ListField(child=serializers.CharField())


class SkillMatchResultSerializer(serializers.Serializer):
    compatibility_percentage = serializers.IntegerField(min_value=0, max_value=100)
    matched_skills = serializers.ListField(child=serializers.DictField())
    missing_skills = serializers.ListField(child=serializers.DictField())
