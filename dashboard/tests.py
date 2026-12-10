from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from videos.models import ActivityLog, Video

User = get_user_model()


class VideoManagerTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", "owner@x.com", "StrongPass123!", role=User.Role.CUSTOMER)
        self.other = User.objects.create_user("other", "other@x.com", "StrongPass123!", role=User.Role.CUSTOMER)
        self.video = Video.objects.create(owner=self.owner, title="My first clip", prompt="A sunrise over hills", status=Video.Status.READY)
        self.foreign = Video.objects.create(owner=self.other, title="Not yours", prompt="Private", status=Video.Status.READY)

    def test_manager_requires_login(self):
        response = self.client.get(reverse("dashboard:video_manager"))
        self.assertEqual(response.status_code, 302)

    def test_manager_lists_only_own_videos(self):
        self.client.login(username="owner", password="StrongPass123!")
        response = self.client.get(reverse("dashboard:video_manager"))
        self.assertEqual(response.status_code, 200)
        titles = [v.title for v in response.context["page"]]
        self.assertIn("My first clip", titles)
        self.assertNotIn("Not yours", titles)

    def test_search_filters_by_title(self):
        self.client.login(username="owner", password="StrongPass123!")
        response = self.client.get(reverse("dashboard:video_manager"), {"q": "first"})
        self.assertEqual(len(response.context["page"]), 1)

    def test_rename_updates_title(self):
        self.client.login(username="owner", password="StrongPass123!")
        response = self.client.post(reverse("dashboard:video_rename", args=[self.video.pk]), {"title": "Renamed clip"})
        self.assertRedirects(response, reverse("dashboard:video_manager"))
        self.video.refresh_from_db()
        self.assertEqual(self.video.title, "Renamed clip")

    def test_cannot_rename_foreign_video(self):
        self.client.login(username="owner", password="StrongPass123!")
        response = self.client.post(reverse("dashboard:video_rename", args=[self.foreign.pk]), {"title": "Hacked"})
        self.assertEqual(response.status_code, 404)

    def test_duplicate_creates_draft_without_credits(self):
        self.client.login(username="owner", password="StrongPass123!")
        before = Video.objects.filter(owner=self.owner).count()
        self.client.post(reverse("dashboard:video_duplicate", args=[self.video.pk]))
        self.assertEqual(Video.objects.filter(owner=self.owner).count(), before + 1)
        copy = Video.objects.filter(owner=self.owner).order_by("-pk").first()
        self.assertEqual(copy.credits_used, 0)
        self.assertEqual(copy.status, Video.Status.QUEUED)

    def test_delete_requires_post(self):
        self.client.login(username="owner", password="StrongPass123!")
        self.client.get(reverse("dashboard:video_delete_confirm", args=[self.video.pk]))
        self.assertTrue(Video.objects.filter(pk=self.video.pk).exists())
        self.client.post(reverse("dashboard:video_delete_confirm", args=[self.video.pk]))
        self.assertFalse(Video.objects.filter(pk=self.video.pk).exists())
        self.assertTrue(ActivityLog.objects.filter(action="video.delete").exists())

    def test_bulk_delete_only_removes_own_videos(self):
        self.client.login(username="owner", password="StrongPass123!")
        self.client.post(reverse("dashboard:video_bulk_action"), {"action": "delete", "video_ids": [self.video.pk, self.foreign.pk]})
        self.assertFalse(Video.objects.filter(pk=self.video.pk).exists())
        self.assertTrue(Video.objects.filter(pk=self.foreign.pk).exists())