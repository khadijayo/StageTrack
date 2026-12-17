from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ApplyToOpportunityView, CompanyOpportunityViewSet, EligibilityView, PublicOpportunityDetail, PublicOpportunityList, SavedOpportunityDelete, SavedOpportunityListCreate, SkillMatchView, UniversityRecommendationListCreate

company_router = DefaultRouter()
company_router.register("", CompanyOpportunityViewSet, basename="company-opportunity")

urlpatterns = [
    path("", PublicOpportunityList.as_view(), name="opportunity-list"),
    path("<int:pk>/", PublicOpportunityDetail.as_view(), name="opportunity-detail"),
    path("<int:pk>/apply/", ApplyToOpportunityView.as_view(), name="opportunity-apply"),
    path("<int:pk>/eligibility/", EligibilityView.as_view(), name="opportunity-eligibility"),
    path("<int:pk>/skill-match/", SkillMatchView.as_view(), name="opportunity-skill-match"),
    path("saved/", SavedOpportunityListCreate.as_view(), name="saved-opportunities"),
    path("saved/<int:pk>/", SavedOpportunityDelete.as_view(), name="saved-opportunity-delete"),
    path("university-recommendations/", UniversityRecommendationListCreate.as_view(), name="university-recommendations"),
]
