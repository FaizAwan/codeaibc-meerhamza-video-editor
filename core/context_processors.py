from .models import WebsiteSettings


def site_settings(request):
    """Makes website branding available in every template."""
    return {"site": WebsiteSettings.get_solo()}