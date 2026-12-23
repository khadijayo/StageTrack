from django.urls import include, path
from applications.views import CompanyApplicants
from opportunities.views import (
    UniversityRecommendationListCreate, UniversityRepostDelete, UniversityRepostListCreate,
    UniversityValidationDecision, UniversityValidationList,
)
from placements.views import UniversityPlacementList
from . import views

university_announcement_list = views.UniversityAnnouncementViewSet.as_view({"get": "list", "post": "create"})
university_announcement_detail = views.UniversityAnnouncementViewSet.as_view({"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"})
university_announcement_publish = views.UniversityAnnouncementViewSet.as_view({"post": "publish"})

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
    path("universities/me/representatives/", views.UniversityRepresentativeList.as_view(), name="university-representatives"),
    path("universities/me/announcements/", university_announcement_list, name="university-announcement-list"),
    path("universities/me/announcements/<int:pk>/", university_announcement_detail, name="university-announcement-detail"),
    path("universities/me/announcements/<int:pk>/publish/", university_announcement_publish, name="university-announcement-publish"),
    path("universities/me/validations/", UniversityValidationList.as_view(), name="university-validation-list"),
    path("universities/me/validations/<int:pk>/", UniversityValidationDecision.as_view(), name="university-validation-decision"),
    path("universities/me/reposts/", UniversityRepostListCreate.as_view(), name="university-repost-list"),
    path("universities/me/reposts/<int:pk>/", UniversityRepostDelete.as_view(), name="university-repost-detail"),
    path("admin/universities/<int:pk>/verification/", views.AdminVerifyUniversity.as_view(), name="admin-university-verification"),
    path("admin/university-representatives/", views.AdminUniversityRepresentativeList.as_view(), name="admin-university-representative-list"),
    path("admin/university-representatives/<int:pk>/", views.AdminReviewUniversityRepresentative.as_view(), name="admin-university-representative-review"),
    path("universities/<int:pk>/", views.PublicUniversityDetail.as_view(), name="university-detail"),
]
