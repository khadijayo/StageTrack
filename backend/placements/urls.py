from django.urls import path
from .views import StudentConsentList, StudentConsentRevoke, StudentPlacementList, UniversityPlacementList

urlpatterns = [
    path("me/placements/", StudentPlacementList.as_view(), name="student-placements"),
    path("me/consents/", StudentConsentList.as_view(), name="student-consents"),
    path("me/consents/<int:pk>/revoke/", StudentConsentRevoke.as_view(), name="student-consent-revoke"),
    path("university/placements/", UniversityPlacementList.as_view(), name="university-placements"),
]
