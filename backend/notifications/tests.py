from django.db import IntegrityError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from .models import Notification


class NotificationApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="notify@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.other = User.objects.create_user(email="other-notify@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.item = Notification.objects.create(user=self.user, title="Status updated", message="Application reviewed.", category="APPLICATION", target_url="/applications/1/", dedupe_key="application-status:1:UNDER_REVIEW")
        self.other_item = Notification.objects.create(user=self.other, title="Private", message="Only for another user.")

    def test_unread_count_and_owned_read_actions(self):
        self.client.force_authenticate(self.user)
        count = self.client.get(reverse("notification-unread-count"))
        self.assertEqual(count.status_code, status.HTTP_200_OK)
        self.assertEqual(count.data["unread_count"], 1)
        hidden = self.client.patch(reverse("notification-read", args=(self.other_item.pk,)))
        self.assertEqual(hidden.status_code, status.HTTP_404_NOT_FOUND)
        read = self.client.patch(reverse("notification-read", args=(self.item.pk,)))
        self.assertEqual(read.status_code, status.HTTP_200_OK)
        self.item.refresh_from_db()
        self.assertTrue(self.item.is_read)
        self.assertEqual(self.client.get(reverse("notification-unread-count")).data["unread_count"], 0)

    def test_read_all_is_private_and_dedupe_constraint_is_enforced(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(reverse("notification-read-all"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.other_item.refresh_from_db()
        self.assertFalse(self.other_item.is_read)
        with self.assertRaises(IntegrityError):
            Notification.objects.create(user=self.user, title="Duplicate", message="Duplicate.", dedupe_key="application-status:1:UNDER_REVIEW")
