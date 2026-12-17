from rest_framework import serializers
from .models import StudentExperience, StudentProfile, StudentProject


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        exclude = ("user",)
        read_only_fields = ("created_at", "updated_at")


class StudentProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProject
        exclude = ("student",)


class StudentExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentExperience
        exclude = ("student",)
