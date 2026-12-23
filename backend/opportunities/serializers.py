from rest_framework import serializers
from organizations.models import UniversityProfile
from .models import Opportunity, SavedOpportunity, UniversityOpportunityRecommendation, UniversityOpportunityRepost, UniversityOpportunityValidation


class OpportunitySerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    country_name = serializers.CharField(source="country.name", read_only=True)

    class Meta:
        model = Opportunity
        exclude = ("created_at", "updated_at")
        read_only_fields = ("company", "published_at")

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        deadline = attrs.get("application_deadline", getattr(self.instance, "application_deadline", None))
        if start_date and deadline and deadline.date() > start_date:
            raise serializers.ValidationError({"application_deadline": "The application deadline must be on or before the opportunity start date."})
        duration = attrs.get("duration_weeks", getattr(self.instance, "duration_weeks", None))
        if duration is not None and duration < 1:
            raise serializers.ValidationError({"duration_weeks": "Duration must be at least one week."})
        return attrs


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


class UniversityOpportunityValidationSerializer(serializers.ModelSerializer):
    opportunity_detail = OpportunitySerializer(source="opportunity", read_only=True)
    university_name = serializers.CharField(source="university.name", read_only=True)
    requested_by_name = serializers.CharField(source="requested_by.get_full_name", read_only=True, allow_null=True)
    reviewed_by_name = serializers.CharField(source="reviewed_by.get_full_name", read_only=True, allow_null=True)

    class Meta:
        model = UniversityOpportunityValidation
        fields = ("id", "university", "university_name", "opportunity", "opportunity_detail", "requested_by", "requested_by_name", "reviewed_by", "reviewed_by_name", "status", "comment", "requested_at", "reviewed_at")
        read_only_fields = fields


class UniversityOpportunityValidationRequestSerializer(serializers.Serializer):
    university = serializers.PrimaryKeyRelatedField(queryset=UniversityProfile.objects.all())


class UniversityOpportunityValidationDecisionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=(UniversityOpportunityValidation.Status.APPROVED, UniversityOpportunityValidation.Status.REJECTED))
    comment = serializers.CharField(max_length=500, required=False, allow_blank=True)


class UniversityOpportunityRepostSerializer(serializers.ModelSerializer):
    opportunity_detail = OpportunitySerializer(source="opportunity", read_only=True)
    university_name = serializers.CharField(source="university.name", read_only=True)

    class Meta:
        model = UniversityOpportunityRepost
        fields = ("id", "university", "university_name", "opportunity", "opportunity_detail", "reposted_by", "reposted_at")
        read_only_fields = ("id", "university", "university_name", "opportunity_detail", "reposted_by", "reposted_at")


class EligibilityResultSerializer(serializers.Serializer):
    eligible = serializers.BooleanField()
    reasons = serializers.ListField(child=serializers.CharField())


class SkillMatchResultSerializer(serializers.Serializer):
    compatibility_percentage = serializers.IntegerField(min_value=0, max_value=100)
    matched_skills = serializers.ListField(child=serializers.DictField())
    missing_skills = serializers.ListField(child=serializers.DictField())
