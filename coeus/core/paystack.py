"""Paystack integration: start a checkout, verify a payment, activate the plan.

Flow
  1. start_checkout() creates a *pending* Subscription + PaymentTransaction and
     asks Paystack for a hosted checkout page (transaction/initialize).
  2. The client pays on Paystack and is sent back to our callback URL.
  3. Both the callback and the webhook (charge.success) call
     verify_and_activate(), which asks Paystack's API for the authoritative
     result and activates the plan only if the amount, currency and reference
     match exactly. It is idempotent, so callback + webhook never double-credit.

Amounts are sent to Paystack in kobo (₦1 = 100 kobo).
"""
import hashlib
import hmac
import json
import logging
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import timedelta
from decimal import Decimal

from django.conf import settings

from .http import urlopen
from django.db import transaction
from django.utils import timezone

from .models import PaymentTransaction, Subscription, create_notification

logger = logging.getLogger(__name__)

API_BASE = "https://api.paystack.co"


class PaystackError(Exception):
    pass


def is_configured():
    return bool(settings.PAYSTACK_SECRET_KEY)


def _request(method, path, payload=None):
    """Call the Paystack API and return the decoded JSON body."""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{API_BASE}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "coeus-django",
        },
    )
    try:
        with urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:500]
        logger.error("Paystack %s %s failed: HTTP %s %s", method, path, exc.code, body)
        raise PaystackError(f"Paystack returned HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        logger.error("Paystack %s %s failed: %s", method, path, exc)
        raise PaystackError("Could not reach Paystack") from exc


def plan_amount_kobo(plan_info):
    return int(plan_info["price"]) * 100


def start_checkout(user, plan_id, callback_url, cancel_url):
    """Create pending records and return Paystack's hosted checkout URL."""
    plans = settings.SUBSCRIPTION_PLANS
    if plan_id not in plans:
        raise PaystackError("Unknown plan")
    plan_info = plans[plan_id]
    reference = f"PS-{uuid.uuid4().hex[:16].upper()}"

    with transaction.atomic():
        sub = Subscription.objects.create(
            user=user,
            plan=plan_id,
            status="pending",
            amount=plan_info["price"],
            payment_method="paystack",
            reference=reference,
            sessions_allocated=plan_info["sessions"],
            sessions_remaining=0,  # set on activation
        )
        PaymentTransaction.objects.create(
            user=user,
            subscription=sub,
            reference=reference,
            amount=plan_info["price"],
            currency="NGN",
            channel="paystack",
            status="pending",
        )

    result = _request("POST", "/transaction/initialize", {
        "email": user.email,
        "amount": plan_amount_kobo(plan_info),
        "currency": "NGN",
        "reference": reference,
        "callback_url": callback_url,
        "metadata": {
            "user_id": user.id,
            "plan": plan_id,
            "subscription_id": sub.id,
            "cancel_action": cancel_url,
        },
    })
    if not result.get("status") or not result.get("data", {}).get("authorization_url"):
        Subscription.objects.filter(pk=sub.pk).update(status="cancelled", admin_notes="Paystack initialize failed")
        PaymentTransaction.objects.filter(reference=reference).update(status="failed", raw_response=result)
        raise PaystackError(result.get("message", "Paystack could not start the payment"))
    return result["data"]["authorization_url"], reference


def verify_signature(raw_body, signature):
    """Webhook authenticity: HMAC-SHA512 of the raw body with our secret key."""
    if not signature or not settings.PAYSTACK_SECRET_KEY:
        return False
    expected = hmac.new(settings.PAYSTACK_SECRET_KEY.encode(), raw_body, hashlib.sha512).hexdigest()
    return hmac.compare_digest(expected, signature)


def verify_and_activate(reference):
    """Ask Paystack for the payment result and activate the plan if it is valid.

    Returns one of: "activated", "already_active", "failed", "pending", "unknown".
    Safe to call any number of times for the same reference.
    """
    try:
        txn = PaymentTransaction.objects.select_related("subscription", "user").get(
            reference=reference, channel="paystack"
        )
    except PaymentTransaction.DoesNotExist:
        logger.warning("Paystack verify: unknown reference %s", reference)
        return "unknown"

    if txn.status == "success":
        return "already_active"

    result = _request("GET", f"/transaction/verify/{urllib.parse.quote(reference)}")
    data = result.get("data") or {}
    paystack_status = data.get("status")

    if paystack_status != "success":
        if paystack_status in ("failed", "abandoned", "reversed"):
            with transaction.atomic():
                locked = PaymentTransaction.objects.select_for_update().get(pk=txn.pk)
                if locked.status == "pending":
                    locked.status = "failed"
                    locked.raw_response = data
                    locked.save(update_fields=["status", "raw_response"])
                    if locked.subscription_id:
                        Subscription.objects.filter(pk=locked.subscription_id, status="pending").update(
                            status="cancelled", admin_notes=f"Paystack: {paystack_status}"
                        )
            return "failed"
        return "pending"

    plan_info = settings.SUBSCRIPTION_PLANS.get(txn.subscription.plan if txn.subscription else "")
    expected_kobo = int(Decimal(txn.amount) * 100)
    if (
        not plan_info
        or data.get("reference") != reference
        or data.get("currency") != "NGN"
        or int(data.get("amount", -1)) != expected_kobo
    ):
        logger.error(
            "Paystack verify MISMATCH for %s: got amount=%s currency=%s ref=%s, expected %s NGN",
            reference, data.get("amount"), data.get("currency"), data.get("reference"), expected_kobo,
        )
        with transaction.atomic():
            PaymentTransaction.objects.filter(pk=txn.pk, status="pending").update(
                status="failed", raw_response=data
            )
        return "failed"

    with transaction.atomic():
        locked = PaymentTransaction.objects.select_for_update().get(pk=txn.pk)
        if locked.status == "success":
            return "already_active"
        sub = Subscription.objects.select_for_update().get(pk=locked.subscription_id)
        now = timezone.now()

        # A new plan replaces any current one (same rule as bank-transfer approval).
        sub.user.subscriptions.filter(status="active").exclude(pk=sub.pk).update(status="expired")

        sub.status = "active"
        sub.start_date = now
        sub.end_date = now + timedelta(days=plan_info.get("duration_days", 30))
        sub.sessions_allocated = plan_info["sessions"]
        sub.sessions_remaining = plan_info["sessions"]
        sub.admin_notes = f"Paid via Paystack ({data.get('channel', 'card')}) on {now:%Y-%m-%d %H:%M}"
        sub.save()

        locked.status = "success"
        locked.verified_at = now
        locked.raw_response = data
        locked.save(update_fields=["status", "verified_at", "raw_response"])

    create_notification(
        user=sub.user,
        notification_type="subscription",
        title="Your plan is active",
        message=f"Payment received. Your {plan_info['name']} plan with {plan_info['sessions']} sessions is active.",
        link="/appointments/book/",
    )
    logger.info("Paystack: activated subscription %s for user %s", sub.pk, sub.user_id)
    return "activated"
