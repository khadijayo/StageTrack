from django.urls import path
from .views import ApplicationDetail, ChangeApplicationStatus, CompanyApplicants, StudentApplicationList, WithdrawApplication

urlpatterns = [
    path("<int:pk>/", ApplicationDetail.as_view(), name="application-detail"),
    path("<int:pk>/status/", ChangeApplicationStatus.as_view(), name="application-status"),
    path("<int:pk>/withdraw/", WithdrawApplication.as_view(), name="application-withdraw"),
]
