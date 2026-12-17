from django.contrib import admin
from .models import Opportunity, SavedOpportunity, UniversityOpportunityRecommendation

admin.site.register(Opportunity)
admin.site.register(SavedOpportunity)
admin.site.register(UniversityOpportunityRecommendation)
