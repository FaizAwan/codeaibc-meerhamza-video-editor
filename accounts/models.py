"""Custom user with three roles: super_admin, customer, staff."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    """Named role with a list of permission codes."""
    code = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Permission(models.Model):
    """Configurable permission used by Staff accounts."""
    code = models.SlugField(max_length=60, unique=True)
    label = models.CharField(max_length=120)
    module = models.CharField(max_length=60)

    class Meta:
        ordering = ["module", "label"]

    def __str__(self):
        return f"{self.module}: {self.label}"


class User(AbstractUser):
    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Admin"
        CUSTOMER = "customer", "Customer"
        STAFF = "staff", "Staff / Support Admin"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER, db_index=True)
    phone = models.CharField(max_length=30, blank=True)
    is_suspended = models.BooleanField(default=False, db_index=True)
    credits = models.PositiveIntegerField(default=0)
    permissions = models.ManyToManyField(Permission, blank=True, related_name="users")
    email = models.EmailField("email address", unique=True)

    REQUIRED_FIELDS = ["email"]

    class Meta:
        ordering = ["-date_joined"]

    @property
    def is_super_admin(self):
        return self.role == self.Role.SUPER_ADMIN or self.is_superuser

    @property
    def is_staff_member(self):
        return self.role == self.Role.STAFF

    @property
    def is_customer(self):
        return self.role == self.Role.CUSTOMER

    def has_module_permission(self, code):
        """Super Admin has everything; staff need an explicit permission."""
        if self.is_super_admin:
            return True
        if self.is_staff_member:
            return self.permissions.filter(code=code).exists()
        return False

    def __str__(self):
        return self.get_full_name() or self.username


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    company = models.CharField(max_length=150, blank=True)
    country = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)
    brand_color = models.CharField(max_length=7, default="#3b82f6")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user}"


class Staff(models.Model):
    """Extra staff information linked to a User with the STAFF role."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="staff_profile")
    job_title = models.CharField(max_length=100, default="Support Agent")
    department = models.CharField(max_length=100, blank=True)
    hired_on = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} ({self.job_title})"