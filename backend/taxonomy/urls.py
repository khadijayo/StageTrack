from django.urls import path
from . import views

urlpatterns = [
    path("countries/", views.CountryList.as_view(), name="country-list"),
    path("specialties/", views.SpecialtyList.as_view(), name="specialty-list"),
    path("skills/", views.SkillList.as_view(), name="skill-list"),
    path("degrees/", views.DegreeLevelList.as_view(), name="degree-list"),
    path("languages/", views.LanguageList.as_view(), name="language-list"),
    path("industries/", views.IndustryList.as_view(), name="industry-list"),
]
