from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from videos.models import Plan, Template

from .forms import ContactForm
from .models import Announcement, FAQ, Testimonial


def home(request):
    context = {
        "plans": Plan.objects.filter(is_active=True).order_by("monthly_price"),
        "templates_list": Template.objects.filter(is_featured=True, is_active=True)[:6],
        "testimonials": Testimonial.objects.filter(is_published=True)[:6],
        "faqs": FAQ.objects.filter(is_published=True),
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")


def features(request):
    return render(request, "core/features.html")


def ai_tools(request):
    from core.models import AIToolSetting
    return render(request, "core/ai_tools.html", {"tools": AIToolSetting.objects.all()})


def pricing(request):
    return render(request, "core/pricing.html", {"plans": Plan.objects.filter(is_active=True).order_by("monthly_price")})


def templates_page(request):
    return render(request, "core/templates_page.html", {"templates_list": Template.objects.filter(is_active=True)})


@require_http_methods(["GET", "POST"])
def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Thanks! Our team will reply within 24 hours.")
        return redirect("core:contact")
    return render(request, "core/contact.html", {"form": form, "announcements": Announcement.objects.filter(is_published=True)[:3]})