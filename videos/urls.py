from django.urls import path

from . import views

app_name = "videos"

urlpatterns = [
    path("create/", views.create_video, name="create"),
    path("videos/<int:pk>/", views.video_detail, name="video_detail"),
    path("videos/<int:pk>/delete/", views.video_delete, name="video_delete"),
    path("api/credits/", views.api_credits, name="api_credits"),
]