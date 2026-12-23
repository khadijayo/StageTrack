from django.urls import path
from .views import MarkAllNotificationsRead, MarkNotificationRead, NotificationList, UnreadNotificationCount

urlpatterns = [
    path("", NotificationList.as_view(), name="notification-list"),
    path("read-all/", MarkAllNotificationsRead.as_view(), name="notification-read-all"),
    path("unread-count/", UnreadNotificationCount.as_view(), name="notification-unread-count"),
    path("<int:pk>/read/", MarkNotificationRead.as_view(), name="notification-read"),
]
