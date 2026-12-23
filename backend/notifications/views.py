from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Notification
from .serializers import ActionResponseSerializer, NotificationSerializer, UnreadCountSerializer


class NotificationList(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Notification.objects.none()
        return Notification.objects.filter(user=self.request.user)

class MarkNotificationRead(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = NotificationSerializer

    def patch(self, request, pk):
        item = get_object_or_404(Notification, pk=pk, user=request.user)
        if not item.is_read:
            item.is_read = True
            item.read_at = timezone.now()
            item.save(update_fields=("is_read", "read_at"))
        return Response(NotificationSerializer(item).data)


class MarkAllNotificationsRead(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ActionResponseSerializer

    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True, read_at=timezone.now())
        return Response({"updated": True})


class UnreadNotificationCount(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UnreadCountSerializer

    def get(self, request):
        return Response({"unread_count": Notification.objects.filter(user=request.user, is_read=False).count()})
