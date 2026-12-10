"""Blocks regular users when Maintenance mode is enabled in Website settings."""
from django.shortcuts import render

from core.models import WebsiteSettings


class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        settings_obj = WebsiteSettings.get_solo()
        if settings_obj.maintenance_mode:
            user = getattr(request, "user", None)
            is_admin = bool(user and user.is_authenticated and user.is_super_admin)
            path = request.path
            allowed = path.startswith("/admin/") or path.startswith("/accounts/login")
            if not is_admin and not allowed:
                return render(request, "core/maintenance.html", status=503)
        return self.get_response(request)