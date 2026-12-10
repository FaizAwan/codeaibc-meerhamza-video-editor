from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("features/", views.features, name="features"),
    path("ai-tools/", views.ai_tools, name="ai_tools"),
    path("pricing/", views.pricing, name="pricing"),
    path("templates/", views.templates_page, name="templates"),
    path("contact/", views.contact, name="contact"),
]