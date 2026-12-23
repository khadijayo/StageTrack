from django.urls import path
from . import views
from opportunities.views import SavedOpportunityDelete, SavedOpportunityListCreate

urlpatterns = [
    path("me/", views.StudentMe.as_view(), name="student-me"),
    path("me/dashboard/", views.StudentDashboard.as_view(), name="student-dashboard"),
    path("me/cv/", views.StudentCVUpload.as_view(), name="student-cv"),
    path("me/saved-opportunities/", SavedOpportunityListCreate.as_view(), name="student-saved-opportunities"),
    path("me/saved-opportunities/<int:pk>/", SavedOpportunityDelete.as_view(), name="student-saved-opportunity-delete"),
    path("me/applications/", views.StudentApplications.as_view(), name="student-applications"),
    path("me/university-announcements/", views.StudentUniversityAnnouncements.as_view(), name="student-university-announcements"),
    path("me/university-reposts/", views.StudentUniversityReposts.as_view(), name="student-university-reposts"),
    path("me/projects/", views.StudentProjectListCreate.as_view(), name="student-project-list"),
    path("me/projects/<int:pk>/", views.StudentProjectDetail.as_view(), name="student-project-detail"),
    path("me/experiences/", views.StudentExperienceListCreate.as_view(), name="student-experience-list"),
    path("me/experiences/<int:pk>/", views.StudentExperienceDetail.as_view(), name="student-experience-detail"),
]
