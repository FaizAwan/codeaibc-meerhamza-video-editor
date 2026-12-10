"""Website content managed by the Super Admin."""
from django.db import models


class WebsiteSettings(models.Model):
    """Singleton with site name, logo, favicon, theme and SMTP config."""
    site_name = models.CharField(max_length=100, default="VideoCraft AI")
    logo = models.ImageField(upload_to="branding/", blank=True, null=True)
    favicon = models.ImageField(upload_to="branding/", blank=True, null=True)
    primary_color = models.CharField(max_length=7, default="#3b82f6")
    accent_color = models.CharField(max_length=7, default="#8b5cf6")
    currency = models.CharField(max_length=3, default="USD")
    currency_symbol = models.CharField(max_length=5, default="$")
    maintenance_mode = models.BooleanField(default=False)
    smtp_host = models.CharField(max_length=150, blank=True)
    smtp_port = models.PositiveIntegerField(default=587)
    smtp_user = models.CharField(max_length=150, blank=True)
    smtp_password = models.CharField(max_length=255, blank=True)
    contact_email = models.EmailField(default="hello@videocraft.ai")
    social_twitter = models.URLField(blank=True, default="https://x.com")
    social_youtube = models.URLField(blank=True, default="https://youtube.com")
    social_instagram = models.URLField(blank=True, default="https://instagram.com")
    social_linkedin = models.URLField(blank=True, default="https://linkedin.com")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Website settings"
        verbose_name_plural = "Website settings"

    def save(self, *args, **kwargs):
        self.pk = 1  # enforce singleton
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return self.site_name


class AIToolSetting(models.Model):
    """Enable/disable each AI tool and set its credit cost."""
    key = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=255, blank=True)
    enabled = models.BooleanField(default=True)
    credit_cost = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Banner(models.Model):
    title = models.CharField(max_length=150)
    message = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.question


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100, blank=True)
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Announcement(models.Model):
    title = models.CharField(max_length=150)
    body = models.TextField()
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} from {self.name}"