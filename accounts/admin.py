from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Permission, Role, Staff, User, UserProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("VideoCraft", {"fields": ("role", "phone", "is_suspended", "credits", "permissions")}),
    )
    list_display = ("username", "email", "role", "is_suspended", "credits", "is_active")
    list_filter = ("role", "is_suspended", "is_active")
    search_fields = ("username", "email", "first_name", "last_name")


admin.site.register(Role)
admin.site.register(Permission)
admin.site.register(UserProfile)
admin.site.register(Staff)