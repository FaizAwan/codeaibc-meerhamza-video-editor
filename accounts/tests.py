from django.test import TestCase

from .models import User


class RoleTests(TestCase):
    def test_customer_has_no_admin_permissions(self):
        user = User.objects.create_user("c1", "c1@x.com", "StrongPass123!", role=User.Role.CUSTOMER)
        self.assertFalse(user.has_module_permission("users.manage"))

    def test_super_admin_has_all_permissions(self):
        user = User.objects.create_user("a1", "a1@x.com", "StrongPass123!", role=User.Role.SUPER_ADMIN)
        self.assertTrue(user.has_module_permission("anything"))