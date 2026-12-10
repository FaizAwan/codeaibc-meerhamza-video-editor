from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.redirect_by_role, name="redirect"),
    path("admin/", views.super_admin_home, name="super_admin_home"),
    path("admin/users/", views.admin_users, name="admin_users"),
    path("admin/users/<int:pk>/toggle-suspend/", views.toggle_suspend, name="toggle_suspend"),
    path("admin/users/<int:pk>/delete/", views.delete_user, name="delete_user"),
    path("admin/videos/", views.admin_videos, name="admin_videos"),
    path("admin/activity/", views.admin_activity, name="admin_activity"),
    path("customer/", views.customer_home, name="customer_home"),
    path("customer/projects/", views.my_projects, name="my_projects"),
    path("customer/videos/", views.my_videos, name="my_videos"),
    path("customer/manage/", views.video_manager, name="video_manager"),
    path("customer/manage/bulk/", views.video_bulk_action, name="video_bulk_action"),
    path("customer/manage/<int:pk>/rename/", views.video_rename, name="video_rename"),
    path("customer/manage/<int:pk>/duplicate/", views.video_duplicate, name="video_duplicate"),
    path("customer/manage/<int:pk>/delete/", views.video_delete_confirm, name="video_delete_confirm"),
    path("staff/", views.staff_home, name="staff_home"),
]