from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "title", "message", "category", "target_url", "is_read", "created_at", "read_at")
        read_only_fields = fields


class ActionResponseSerializer(serializers.Serializer):
    updated = serializers.BooleanField()
