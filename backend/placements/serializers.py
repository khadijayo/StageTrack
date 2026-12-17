from rest_framework import serializers
from .models import Placement, PlacementConsent


class PlacementSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.user.get_full_name", read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = Placement
        fields = ("id", "student", "student_name", "university", "company", "company_name", "opportunity", "title", "starts_on", "ends_on", "status", "created_at", "updated_at")
        read_only_fields = fields


class PlacementConsentSerializer(serializers.ModelSerializer):
    granted = serializers.BooleanField(default=True)

    class Meta:
        model = PlacementConsent
        fields = ("id", "university", "scope", "granted", "policy_version", "granted_at", "revoked_at", "updated_at")
        read_only_fields = ("id", "granted_at", "revoked_at", "updated_at")
