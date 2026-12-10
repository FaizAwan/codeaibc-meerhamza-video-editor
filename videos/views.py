"""Customer-facing video creation endpoints (AJAX friendly)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import VideoCreateForm
from .models import Video
from .services import InsufficientCredits, charge_and_create_video, run_generation


@login_required
@require_http_methods(["GET", "POST"])
def create_video(request):
    form = VideoCreateForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        tool = data.pop("tool")
        try:
            video = charge_and_create_video(request.user, data, tool)
        except InsufficientCredits:
            messages.error(request, "You do not have enough credits. Please buy more credits.")
            return redirect("videos:create")
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("videos:create")
        run_generation(video)
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": True, "id": video.pk, "status": video.status, "credits": request.user.credits})
        messages.success(request, "Video generated successfully.")
        return redirect("videos:video_detail", pk=video.pk)
    return render(request, "videos/create.html", {"form": form})


@login_required
def video_detail(request, pk):
    video = get_object_or_404(Video, pk=pk, owner=request.user)
    return render(request, "videos/detail.html", {"video": video})


@login_required
@require_http_methods(["POST"])
def video_delete(request, pk):
    video = get_object_or_404(Video, pk=pk, owner=request.user)
    video.delete()
    messages.success(request, "Video deleted.")
    return redirect("dashboard:my_videos")


@login_required
def api_credits(request):
    return JsonResponse({"credits": request.user.credits})