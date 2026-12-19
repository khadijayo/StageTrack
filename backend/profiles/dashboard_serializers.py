from rest_framework import serializers


class StudentDashboardSerializer(serializers.Serializer):
    application_counts = serializers.DictField(child=serializers.IntegerField())
    saved_count = serializers.IntegerField()
    recent_applications = serializers.ListField(child=serializers.DictField())
    saved_opportunities = serializers.ListField(child=serializers.DictField())
    recommended_opportunities = serializers.ListField(child=serializers.DictField())
    upcoming_deadlines = serializers.ListField(child=serializers.DictField())
    profile_completion = serializers.IntegerField()
