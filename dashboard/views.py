"""Role-separated dashboards. Each view checks the role so users only reach their own area."""
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Sum, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from core.models import ContactMessage
from videos.models import ActivityLog, CreditTransaction, Payment, Project, Subscription, SupportTicket, Video

User = get_user_model()


def _require_role(request, check):
    """Return None if allowed, otherwise a redirect response."""
    if not check(request.user):
        messages.error(request, "You do not have access to that area.")
        return redirect("dashboard:redirect")
    return None


@login_required
def redirect_by_role(request):
    user = request.user
    if user.is_super_admin:
        return redirect("dashboard:super_admin_home")
    if user.is_staff_member:
        return redirect("dashboard:staff_home")
    return redirect("dashboard:customer_home")


@login_required
def super_admin_home(request):
    denied = _require_role(request, lambda u: u.is_super_admin)
    if denied:
        return denied
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    context = {
        "total_users": User.objects.count(),
        "active_users": User.objects.filter(is_active=True, is_suspended=False).count(),
        "suspended_users": User.objects.filter(is_suspended=True).count(),
        "total_videos": Video.objects.count(),
        "credits_used": CreditTransaction.objects.filter(kind=CreditTransaction.Kind.USAGE).aggregate(s=Sum("amount"))["s"] or 0,
        "total_revenue": Payment.objects.filter(status=Payment.Status.PAID).aggregate(s=Sum("amount"))["s"] or 0,
        "monthly_revenue": Payment.objects.filter(status=Payment.Status.PAID, created_at__gte=month_start).aggregate(s=Sum("amount"))["s"] or 0,
        "active_subscriptions": Subscription.objects.filter(status=Subscription.Status.ACTIVE, expires_at__gt=now).count(),
        "expired_subscriptions": Subscription.objects.filter(Q(status=Subscription.Status.EXPIRED) | Q(expires_at__lte=now)).count(),
        "recent_users": User.objects.order_by("-date_joined")[:6],
        "recent_payments": Payment.objects.select_related("user")[:6],
        "recent_logs": ActivityLog.objects.select_related("actor")[:8],
        "open_tickets": SupportTicket.objects.filter(status=SupportTicket.Status.OPEN).count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
    }
    return render(request, "dashboard/admin/home.html", context)


@login_required
def admin_users(request):
    denied = _require_role(request, lambda u: u.is_super_admin)
    if denied:
        return denied
    q = request.GET.get("q", "").strip()
    users = User.objects.annotate(video_count=Count("videos"))
    if q:
        users = users.filter(Q(username__icontains=q) | Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
    page = Paginator(users, 15).get_page(request.GET.get("page"))
    return render(request, "dashboard/admin/users.html", {"page": page, "q": q})


@login_required
@require_http_methods(["POST"])
def toggle_suspend(request, pk):
    denied = _require_role(request, lambda u: u.is_super_admin)
    if denied:
        return denied
    target = get_object_or_404(User, pk=pk)
    if target == request.user:
        messages.error(request, "You cannot suspend your own account.")
        return redirect("dashboard:admin_users")
    target.is_suspended = not target.is_suspended
    target.save(update_fields=["is_suspended"])
    action = "suspended" if target.is_suspended else "activated"
    ActivityLog.log(request.user, "user.suspend", f"{target.username} {action}", request.META.get("REMOTE_ADDR"))
    messages.success(request, f"User {target.username} {action}.")
    return redirect("dashboard:admin_users")


@login_required
@require_http_methods(["POST"])
def delete_user(request, pk):
    denied = _require_role(request, lambda u: u.is_super_admin)
    if denied:
        return denied
    target = get_object_or_404(User, pk=pk)
    if target == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect("dashboard:admin_users")
    name = target.username
    target.delete()
    ActivityLog.log(request.user, "user.delete", f"Deleted user {name}", request.META.get("REMOTE_ADDR"))
    messages.success(request, f"User {name} deleted.")
    return redirect("dashboard:admin_users")


@login_required
def admin_videos(request):
    denied = _require_role(request, lambda u: u.is_super_admin)
    if denied:
        return denied
    page = Paginator(Video.objects.select_related("owner"), 15).get_page(request.GET.get("page"))
    return render(request, "dashboard/admin/videos.html", {"page": page})


@login_required
def admin_activity(request):
    denied = _require_role(request, lambda u: u.is_super_admin)
    if denied:
        return denied
    page = Paginator(ActivityLog.objects.select_related("actor"), 25).get_page(request.GET.get("page"))
    return render(request, "dashboard/admin/activity.html", {"page": page})


@login_required
def customer_home(request):
    denied = _require_role(request, lambda u: u.is_customer)
    if denied:
        return denied
    user = request.user
    context = {
        "credits": user.credits,
        "total_videos": Video.objects.filter(owner=user).count(),
        "recent_projects": Project.objects.filter(owner=user)[:4],
        "recent_videos": Video.objects.filter(owner=user)[:5],
        "subscription": Subscription.objects.filter(user=user, status=Subscription.Status.ACTIVE).select_related("plan").first(),
    }
    return render(request, "dashboard/customer/home.html", context)


@login_required
def my_projects(request):
    denied = _require_role(request, lambda u: u.is_customer)
    if denied:
        return denied
    page = Paginator(Project.objects.filter(owner=request.user), 12).get_page(request.GET.get("page"))
    return render(request, "dashboard/customer/projects.html", {"page": page})


@login_required
def my_videos(request):
    denied = _require_role(request, lambda u: u.is_customer)
    if denied:
        return denied
    page = Paginator(Video.objects.filter(owner=request.user), 12).get_page(request.GET.get("page"))
    return render(request, "dashboard/customer/videos.html", {"page": page})


@login_required
def staff_home(request):
    denied = _require_role(request, lambda u: u.is_staff_member or u.is_super_admin)
    if denied:
        return denied
    tickets = SupportTicket.objects.select_related("user").filter(status__in=[SupportTicket.Status.OPEN, SupportTicket.Status.IN_PROGRESS])
    return render(request, "dashboard/staff/home.html", {"tickets": tickets[:20], "messages_count": ContactMessage.objects.filter(is_read=False).count()})