from rest_framework import serializers


class CompanyDashboardSerializer(serializers.Serializer):
    active_offers = serializers.ListField(child=serializers.DictField())
    total_applicants = serializers.IntegerField()
    applicants_by_status = serializers.DictField(child=serializers.IntegerField())
    recent_applications = serializers.ListField(child=serializers.DictField())
    offers_nearing_deadline = serializers.ListField(child=serializers.DictField())


class UniversityDashboardSerializer(serializers.Serializer):
    recommended_opportunities = serializers.ListField(child=serializers.DictField())
    partner_companies = serializers.ListField(child=serializers.DictField())
    placement_summaries = serializers.DictField(child=serializers.IntegerField())
    consent_summary = serializers.DictField(child=serializers.IntegerField())
