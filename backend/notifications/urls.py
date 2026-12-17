from django.urls import path
from .views import MarkAllNotificationsRead, MarkNotificationRead, NotificationList

urlpatterns = [
    path("", NotificationList.as_view(), name="notification-list"),
    path("read-all/", MarkAllNotificationsRead.as_view(), name="notification-read-all"),
    path("<int:pk>/read/", MarkNotificationRead.as_view(), name="notification-read"),
]
