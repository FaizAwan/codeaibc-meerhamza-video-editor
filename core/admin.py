from django.contrib import admin

from .models import AIToolSetting, Announcement, Banner, ContactMessage, FAQ, Testimonial, WebsiteSettings

admin.site.register(WebsiteSettings)
admin.site.register(AIToolSetting)
admin.site.register(Banner)
admin.site.register(FAQ)
admin.site.register(Testimonial)
admin.site.register(Announcement)
admin.site.register(ContactMessage)