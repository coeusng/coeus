import hashlib
import hmac
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import redirect, resolve_url
from django.utils.http import url_has_allowed_host_and_scheme

logger = logging.getLogger(__name__)


def safe_redirect(request, target, default):
    """Redirect to `target` only if it stays on this site; otherwise to `default`.

    `target` may be a URL path or a URL pattern name (resolve_url handles both).
    """
    if target:
        try:
            resolved = resolve_url(target)
        except Exception:
            resolved = None
        if resolved and url_has_allowed_host_and_scheme(
            resolved, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        ):
            return redirect(resolved)
    return redirect(default)


def video_room_name(user_a, user_b):
    """Unguessable, stable Jitsi room name for a client–therapist pair."""
    low, high = sorted([user_a.id, user_b.id])
    digest = hmac.new(
        settings.SECRET_KEY.encode(), f"coeus-room:{low}:{high}".encode(), hashlib.sha256
    ).hexdigest()[:24]
    return f"coeus-{digest}"


def display_name(user):
    """Best human-readable name for any user."""
    if user is None:
        return ""
    try:
        name = user.onboarding.display_name
        if name:
            return name
    except Exception:
        pass
    try:
        name = user.therapist_profile.display_name
        if name:
            return name
    except Exception:
        pass
    return user.email.split("@")[0]


def send_crisis_alert(patient, reason):
    """Urgent alert that a client may be at risk.

    Creates an in-app notification for every admin and for the client's most
    recent therapist, and emails them plus settings.CRISIS_ALERT_EMAILS.
    Emails deliberately contain no clinical detail — only a link to log in.
    """
    from .models import Appointment, CoeusUser, Notification

    recipients = {u.id: u for u in CoeusUser.objects.filter(role="admin", is_active=True)}
    latest = (
        Appointment.objects.filter(user=patient, therapist__isnull=False)
        .select_related("therapist")
        .order_by("-created_at")
        .first()
    )
    if latest and latest.therapist.is_active:
        recipients[latest.therapist.id] = latest.therapist

    link = f"/therapist/patient/{patient.id}/"
    title = f"URGENT: {display_name(patient)} may be at risk"
    for user in recipients.values():
        Notification.objects.create(
            user=user, notification_type="system", title=title, message=reason, link=link
        )

    emails = {u.email for u in recipients.values()} | set(getattr(settings, "CRISIS_ALERT_EMAILS", []))
    if emails:
        try:
            send_mail(
                subject="COEUS — URGENT: a client may be at risk",
                message=(
                    "A client has been flagged as possibly at risk and needs prompt follow-up.\n\n"
                    f"Open their file: {settings.SITE_URL}{link}\n\n"
                    "Details are only available after signing in."
                ),
                from_email=None,
                recipient_list=sorted(emails),
                fail_silently=False,
            )
        except Exception:
            logger.exception("Crisis alert email failed for patient %s", patient.id)
    if not recipients and not emails:
        logger.error("Crisis alert for patient %s had NO recipients configured.", patient.id)
