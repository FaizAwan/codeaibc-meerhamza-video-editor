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
    path("staff/", views.staff_home, name="staff_home"),
]