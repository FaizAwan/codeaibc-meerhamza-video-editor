"""Business logic: credit accounting, subscriptions, AI generation (real API or labeled demo mode)."""
import logging
from datetime import timedelta
from decimal import Decimal

import requests
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from core.models import AIToolSetting

from .models import AIUsageLog, CreditTransaction, Payment, Plan, Subscription, Video

logger = logging.getLogger(__name__)


class InsufficientCredits(Exception):
    pass


def tool_cost(tool_key):
    """Return credit cost of a tool; raises if disabled."""
    try:
        setting = AIToolSetting.objects.get(key=tool_key)
    except AIToolSetting.DoesNotExist:
        return 10
    if not setting.enabled:
        raise ValueError(f"The tool '{setting.name}' is currently disabled.")
    return setting.credit_cost


@transaction.atomic
def adjust_credits(user, amount, kind, note=""):
    """Add or deduct credits safely. Negative amounts are deducted and cannot exceed balance."""
    locked = User.objects.select_for_update().get(pk=user.pk)
    if amount < 0 and locked.credits + amount < 0:
        raise InsufficientCredits("Not enough credits.")
    locked.credits = locked.credits + amount
    locked.save(update_fields=["credits"])
    user.credits = locked.credits
    CreditTransaction.objects.create(user=locked, amount=amount, kind=kind, note=note)
    return locked.credits


@transaction.atomic
def charge_and_create_video(user, data, tool_key):
    """Deduct credits and create a Video. The video is only created if credits are enough."""
    cost = tool_cost(tool_key)
    adjust_credits(user, -cost, CreditTransaction.Kind.USAGE, f"{tool_key} generation")
    video = Video.objects.create(owner=user, credits_used=cost, tool=tool_key, is_demo=not settings.AI_API_KEY, **data)
    return video


def run_generation(video):
    """Send the job to the external AI API, or mark it as demo mode if no key is configured."""
    if not settings.AI_API_KEY or not settings.AI_API_BASE_URL:
        video.is_demo = True
        video.status = Video.Status.READY
        video.progress = 100
        video.save(update_fields=["is_demo", "status", "progress"])
        AIUsageLog.objects.create(user=video.owner, video=video, tool=video.tool, credits=video.credits_used, is_demo=True, detail="Demo mode – no AI API key configured")
        return video

    try:
        response = requests.post(
            f"{settings.AI_API_BASE_URL.rstrip('/')}/generate",
            headers={"Authorization": f"Bearer {settings.AI_API_KEY}"},
            json={"prompt": video.prompt, "aspect_ratio": video.aspect_ratio, "duration": video.duration_seconds, "resolution": video.resolution, "style": video.style},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        video.output_url = payload.get("output_url", "")
        video.status = Video.Status.PROCESSING
        video.save(update_fields=["output_url", "status"])
        AIUsageLog.objects.create(user=video.owner, video=video, tool=video.tool, credits=video.credits_used, is_demo=False, detail="Job submitted to AI provider")
    except requests.RequestException as exc:
        logger.exception("AI provider error")
        refund(video)
        video.status = Video.Status.FAILED
        video.save(update_fields=["status"])
        AIUsageLog.objects.create(user=video.owner, video=video, tool=video.tool, credits=0, is_demo=False, success=False, detail=str(exc)[:250])
    return video


def refund(video):
    adjust_credits(video.owner, video.credits_used, CreditTransaction.Kind.REFUND, f"Refund for video #{video.pk}")


@transaction.atomic
def subscribe(user, plan, cycle):
    """Create an active subscription, expiring any previous active one. Also records a payment and credits."""
    now = timezone.now()
    Subscription.objects.filter(user=user, status=Subscription.Status.ACTIVE).update(status=Subscription.Status.CANCELLED)
    days = 365 if cycle == Subscription.Cycle.YEARLY else 30
    price = plan.yearly_price if cycle == Subscription.Cycle.YEARLY else plan.monthly_price
    sub = Subscription.objects.create(user=user, plan=plan, cycle=cycle, started_at=now, expires_at=now + timedelta(days=days))
    if price > 0:
        Payment.objects.create(user=user, amount=Decimal(price), description=f"{plan.name} plan ({cycle})", invoice_number=f"INV-{user.pk}-{int(now.timestamp())}")
    if plan.monthly_credits:
        adjust_credits(user, plan.monthly_credits, CreditTransaction.Kind.PURCHASE, f"{plan.name} plan credits")
    return sub