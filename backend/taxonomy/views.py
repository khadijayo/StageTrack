from rest_framework import generics, permissions
from .models import Country, DegreeLevel, Industry, Language, Skill, Specialty
from .serializers import CountrySerializer, DegreeLevelSerializer, IndustrySerializer, LanguageSerializer, SkillSerializer, SpecialtySerializer


class PublicReferenceList(generics.ListAPIView):
    permission_classes = (permissions.AllowAny,)


class CountryList(PublicReferenceList):
    queryset = Country.objects.all()
    serializer_class = CountrySerializer
    pagination_class = None


class SpecialtyList(PublicReferenceList):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer


class SkillList(PublicReferenceList):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class DegreeLevelList(PublicReferenceList):
    queryset = DegreeLevel.objects.all()
    serializer_class = DegreeLevelSerializer


class LanguageList(PublicReferenceList):
    queryset = Language.objects.all()
    serializer_class = LanguageSerializer


class IndustryList(PublicReferenceList):
    queryset = Industry.objects.all()
    serializer_class = IndustrySerializer
