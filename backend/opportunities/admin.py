from django.contrib import admin
from .models import Opportunity, SavedOpportunity, UniversityOpportunityRecommendation, UniversityOpportunityRepost, UniversityOpportunityValidation

admin.site.register(Opportunity)
admin.site.register(SavedOpportunity)
admin.site.register(UniversityOpportunityRecommendation)
admin.site.register(UniversityOpportunityValidation)
admin.site.register(UniversityOpportunityRepost)
