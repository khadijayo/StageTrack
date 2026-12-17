from django.contrib import admin
from .models import CompanyProfile, UniversityCompanyPartnership, UniversityProfile

admin.site.register(CompanyProfile)
admin.site.register(UniversityProfile)
admin.site.register(UniversityCompanyPartnership)
