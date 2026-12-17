from django.urls import include, path
from applications.views import CompanyApplicants
from opportunities.views import UniversityRecommendationListCreate
from placements.views import UniversityPlacementList
from . import views

urlpatterns = [
    path("companies/me/dashboard/", views.CompanyDashboard.as_view(), name="company-dashboard"),
    path("companies/me/opportunities/", include("opportunities.company_urls")),
    path("companies/me/applicants/", CompanyApplicants.as_view(), name="company-applicants"),
    path("companies/", views.PublicCompanyList.as_view(), name="company-list"),
    path("companies/me/", views.CompanyMe.as_view(), name="company-me"),
    path("companies/<int:pk>/", views.PublicCompanyDetail.as_view(), name="company-detail"),
    path("universities/", views.PublicUniversityList.as_view(), name="university-list"),
    path("universities/me/", views.UniversityMe.as_view(), name="university-me"),
    path("universities/me/recommended-opportunities/", UniversityRecommendationListCreate.as_view(), name="university-recommended-opportunities"),
    path("universities/me/placements/", UniversityPlacementList.as_view(), name="university-placement-list"),
    path("universities/me/dashboard/", views.UniversityDashboard.as_view(), name="university-dashboard"),
    path("universities/me/partner-companies/", views.UniversityPartnerCompanies.as_view(), name="university-partner-companies"),
    path("universities/<int:pk>/", views.PublicUniversityDetail.as_view(), name="university-detail"),
]
