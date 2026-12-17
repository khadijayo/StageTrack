from django.contrib import admin
from .models import Country, DegreeLevel, Industry, Language, Skill, Specialty

for model in (Country, DegreeLevel, Industry, Language, Skill, Specialty):
    admin.site.register(model)
