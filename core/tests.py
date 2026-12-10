from django.test import TestCase
from django.urls import reverse


class PublicPagesTests(TestCase):
    def test_home_loads(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)

    def test_pricing_loads(self):
        response = self.client.get(reverse("core:pricing"))
        self.assertEqual(response.status_code, 200)