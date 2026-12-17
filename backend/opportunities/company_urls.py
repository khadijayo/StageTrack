from rest_framework.routers import DefaultRouter
from .views import CompanyOpportunityViewSet

router = DefaultRouter()
router.register("", CompanyOpportunityViewSet, basename="company-opportunity")
urlpatterns = router.urls
