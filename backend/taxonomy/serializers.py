from rest_framework import serializers
from .models import Country, DegreeLevel, Industry, Language, Skill, Specialty


class ReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ("id", "name", "slug")


class CountrySerializer(ReferenceSerializer):
    class Meta(ReferenceSerializer.Meta):
        model = Country
        fields = ReferenceSerializer.Meta.fields + ("code",)


class SpecialtySerializer(ReferenceSerializer):
    class Meta(ReferenceSerializer.Meta):
        model = Specialty


class SkillSerializer(ReferenceSerializer):
    class Meta(ReferenceSerializer.Meta):
        model = Skill


class DegreeLevelSerializer(ReferenceSerializer):
    class Meta(ReferenceSerializer.Meta):
        model = DegreeLevel
        fields = ReferenceSerializer.Meta.fields + ("rank",)


class LanguageSerializer(ReferenceSerializer):
    class Meta(ReferenceSerializer.Meta):
        model = Language
        fields = ReferenceSerializer.Meta.fields + ("code",)


class IndustrySerializer(ReferenceSerializer):
    class Meta(ReferenceSerializer.Meta):
        model = Industry
