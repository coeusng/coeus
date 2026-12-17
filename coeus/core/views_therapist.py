"""Clinician portal.

Access rules:
  * role "therapist" — sees and acts on only the clients who have booked with
    them (and those clients' appointments with them).
  * role "admin" (or superuser) — the clinical lead: sees every client, every
    appointment and every high-risk flag, and is the only role that can approve
    or decline payments.
"""
from datetime import time, timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login
from django.db.models import Avg
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import therapist_required
from .forms import SignInForm
from .models import (
    MOOD_EMOJIS,
    MOOD_LABELS,
    Appointment,
    Assessment,
    ChatMessage,
    MoodEntry,
    OnboardingProfile,
    SessionNote,
    SessionRating,
    Subscription,
    TherapistAvailability,
    TherapyGoal,
    create_notification,
)
from .utils import display_name, safe_redirect, video_room_name
from .views import _conversation, chat_poll_response

User = get_user_model()

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Default working hours to seed for new therapists (Mon–Fri, 9AM–5PM)
DEFAULT_HOURS = [(day, time(9, 0), time(17, 0)) for day in range(5)]


def _ensure_default_availability(therapist_user):
    """Seed default Mon-Fri 9-5 slots if therapist has none yet."""
    if not TherapistAvailability.objects.filter(therapist=therapist_user).exists():
        for day, start, end in DEFAULT_HOURS:
            TherapistAvailability.objects.create(
                therapist=therapist_user, day_of_week=day, start_time=start, end_time=end, is_active=True,
            )


# ─── Scoping helpers ──────────────────────────────────────────────────────────

def _patients_for(clinician):
    patients = User.objects.filter(role="user")
    if clinician.is_clinical_admin:
        return patients
    return patients.filter(appointments__therapist=clinician).distinct()


def _patient_or_404(clinician, patient_id):
    return get_object_or_404(_patients_for(clinician), id=patient_id)


def _appointments_for(clinician):
    if clinician.is_clinical_admin:
        return Appointment.objects.all()
    return Appointment.objects.filter(therapist=clinician)


def _flagged_for(clinician):
    flagged = OnboardingProfile.objects.filter(risk_level="high")
    if clinician.is_clinical_admin:
        return flagged
    return flagged.filter(user__in=_patients_for(clinician))


# ─── Auth ──────────────────────────────────────────────────────────────────────

def therapist_login(request):
    """Separate login page for therapists."""
    if request.user.is_authenticated and request.user.is_therapist:
        return redirect("therapist_dashboard")

    form = SignInForm(request.POST or None)
    error = None

    if request.method == "POST" and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data["email"].lower(),
            password=form.cleaned_data["password"],
        )
        if user is not None and user.is_therapist:
            login(request, user)
            return redirect("therapist_dashboard")
        elif user is not None:
            error = "This account does not have therapist access."
        else:
            error = "Invalid credentials. Please try again."

    return render(request, "core/therapist/login.html", {"form": form, "error": error})


# ─── Dashboard (Triage) ───────────────────────────────────────────────────────

@therapist_required
def therapist_dashboard(request):
    """Triage dashboard — flagged clients, upcoming appointments, availability."""
    me = request.user
    _ensure_default_availability(me)
    is_admin = me.is_clinical_admin

    flagged = _flagged_for(me)
    flagged_profiles = flagged.select_related("user").order_by("-flagged_at")[:20]

    my_appointments = _appointments_for(me)
    upcoming_appointments = (
        my_appointments.filter(status__in=("pending", "confirmed"))
        .select_related("user", "therapist")
        .order_by("appointment_date", "appointment_time")[:20]
    )

    if is_admin:
        pending_subscriptions = (
            Subscription.objects.filter(status="pending").select_related("user").order_by("-created_at")[:10]
        )
        pending_sub_count = Subscription.objects.filter(status="pending").count()
        active_sub_count = Subscription.objects.filter(status="active").count()
    else:
        pending_subscriptions = Subscription.objects.none()
        pending_sub_count = 0
        active_sub_count = Subscription.objects.filter(
            status="active", user__in=_patients_for(me)
        ).count()

    availability = TherapistAvailability.objects.filter(therapist=me).order_by("day_of_week", "start_time")

    therapist_ratings = SessionRating.objects.filter(therapist=me)
    avg_rating_val = therapist_ratings.aggregate(Avg("rating"))["rating__avg"]

    avail_by_day = {}
    for slot in availability:
        avail_by_day.setdefault(DAY_NAMES[slot.day_of_week], []).append(slot)

    return render(request, "core/therapist/dashboard.html", {
        "active_page": "dashboard",
        "is_admin": is_admin,
        "flagged_profiles": flagged_profiles,
        "upcoming_appointments": upcoming_appointments,
        "pending_subscriptions": pending_subscriptions,
        "total_patients": _patients_for(me).filter(onboarding_complete=True).count(),
        "pending_count": my_appointments.filter(status="pending").count(),
        "flagged_count": flagged.count(),
        "active_sub_count": active_sub_count,
        "pending_sub_count": pending_sub_count,
        "availability": availability,
        "avail_by_day": avail_by_day,
        "plans": getattr(settings, "SUBSCRIPTION_PLANS", {}),
        "avg_rating": round(avg_rating_val, 1) if avg_rating_val else None,
        "ratings_count": therapist_ratings.count(),
        "recent_ratings": therapist_ratings.select_related("user").order_by("-created_at")[:5],
        "unread_msg_count": ChatMessage.objects.filter(recipient=me, is_read=False).count(),
    })


# ─── Availability Management ──────────────────────────────────────────────────

@therapist_required
@require_POST
def therapist_availability_toggle(request, slot_id):
    slot = get_object_or_404(TherapistAvailability, id=slot_id, therapist=request.user)
    slot.is_active = not slot.is_active
    slot.save(update_fields=["is_active"])
    return redirect("therapist_dashboard")


@therapist_required
@require_POST
def therapist_availability_add(request):
    day = request.POST.get("day_of_week")
    start = request.POST.get("start_time")
    end = request.POST.get("end_time")

    if day is not None and start and end:
        try:
            day_int = int(day)
            start_time = time.fromisoformat(start)
            end_time = time.fromisoformat(end)
            if 0 <= day_int <= 6 and end_time > start_time:
                TherapistAvailability.objects.get_or_create(
                    therapist=request.user,
                    day_of_week=day_int,
                    start_time=start_time,
                    defaults={"end_time": end_time, "is_active": True},
                )
        except (ValueError, TypeError):
            pass

    return redirect("therapist_dashboard")


@therapist_required
@require_POST
def therapist_availability_delete(request, slot_id):
    slot = get_object_or_404(TherapistAvailability, id=slot_id, therapist=request.user)
    slot.delete()
    return redirect("therapist_dashboard")


# ─── Patient Directory ─────────────────────────────────────────────────────────

@therapist_required
def therapist_patients(request):
    q = request.GET.get("q", "").strip()

    patients = (
        _patients_for(request.user)
        .filter(onboarding_complete=True)
        .select_related("onboarding")
        .order_by("-date_joined")
    )
    if q:
        patients = patients.filter(email__icontains=q) | patients.filter(onboarding__display_name__icontains=q)

    return render(request, "core/therapist/patients.html", {
        "active_page": "patients",
        "patients": patients,
        "q": q,
    })


# ─── Patient Detail ────────────────────────────────────────────────────────────

@therapist_required
def therapist_patient_detail(request, patient_id):
    """Clinical view of a single client. NO journal access — privacy enforced."""
    patient = _patient_or_404(request.user, patient_id)

    try:
        profile = patient.onboarding
    except OnboardingProfile.DoesNotExist:
        profile = None

    note_error = None
    if request.method == "POST":
        content = request.POST.get("note_content", "").strip()
        if content:
            SessionNote.objects.create(therapist=request.user, patient=patient, content=content)
            return redirect("therapist_patient_detail", patient_id=patient.id)
        note_error = "Note content cannot be empty."

    mood_display = [
        {
            "date": entry.date,
            "mood": entry.mood,
            "label": MOOD_LABELS.get(entry.mood, entry.mood),
            "emoji": MOOD_EMOJIS.get(entry.mood, "😐"),
            "score": entry.score,
        }
        for entry in MoodEntry.objects.filter(user=patient).order_by("-date")[:14]
    ]

    return render(request, "core/therapist/patient_detail.html", {
        "active_page": "patients",
        "patient": patient,
        "profile": profile,
        "mood_display": mood_display,
        "goals": TherapyGoal.objects.filter(user=patient).order_by("-week_of", "created_at")[:10],
        "appointments": _appointments_for(request.user).filter(user=patient).order_by("-created_at")[:10],
        "notes": SessionNote.objects.filter(patient=patient).select_related("therapist").order_by("-created_at"),
        "note_error": note_error,
        "assessments": Assessment.objects.filter(user=patient).order_by("-created_at"),
        "ratings": SessionRating.objects.filter(user=patient).order_by("-created_at"),
        "unread_messages_count": ChatMessage.objects.filter(
            sender=patient, recipient=request.user, is_read=False
        ).count(),
        "jitsi_room": video_room_name(request.user, patient),
        "active_subscription": patient.active_subscription,
        "has_active_subscription": patient.has_active_subscription,
        "sessions_remaining": patient.sessions_remaining,
        "sessions_allocated": patient.sessions_allocated,
    })


# ─── Appointment Management ────────────────────────────────────────────────────

def _refund_session(appt):
    """Return one session to the subscription that paid for this appointment."""
    sub = appt.subscription if appt.subscription and appt.subscription.is_currently_active else None
    sub = sub or appt.user.active_subscription
    if sub and sub.sessions_remaining < sub.sessions_allocated:
        sub.sessions_remaining += 1
        sub.save(update_fields=["sessions_remaining"])
        return True
    return False


@therapist_required
@require_POST
def therapist_appointment_action(request, appointment_id):
    """Confirm (with meeting link), decline/cancel (refund session), or mark completed."""
    appt = get_object_or_404(_appointments_for(request.user), id=appointment_id)
    action = request.POST.get("action")
    client_name = display_name(appt.user)

    if action == "confirm" and appt.status == "pending":
        appt.status = "confirmed"
        appt.meeting_link = request.POST.get("meeting_link", "").strip()
        appt.save(update_fields=["status", "meeting_link"])
        create_notification(
            user=appt.user,
            notification_type="appointment",
            title="Your session is confirmed",
            message=f"Your session on {appt.appointment_date} at {appt.appointment_time} is confirmed.",
            link="/dashboard",
        )
        messages.success(request, f"Appointment confirmed for {client_name}.")

    elif action in ("cancel", "decline") and appt.status in ("pending", "confirmed"):
        appt.status = "cancelled"
        appt.admin_notes = request.POST.get("admin_notes", "").strip()
        appt.save(update_fields=["status", "admin_notes"])
        refunded = _refund_session(appt)
        create_notification(
            user=appt.user,
            notification_type="appointment",
            title="Your session was cancelled",
            message="Your therapist cancelled this session."
                    + (" The session has been returned to your plan." if refunded else ""),
            link="/dashboard",
        )
        messages.info(
            request,
            f"Appointment cancelled.{' 1 session refunded to ' + client_name + '.' if refunded else ''}",
        )

    elif action == "completed" and appt.status in ("pending", "confirmed"):
        appt.status = "completed"
        therapist_notes = request.POST.get("therapist_notes", "").strip()
        if therapist_notes:
            appt.therapist_notes = therapist_notes
        appt.save(update_fields=["status", "therapist_notes"])
        messages.success(request, f"Session with {client_name} marked as completed.")

    else:
        messages.error(request, "That action isn't available for this appointment.")

    return safe_redirect(request, request.POST.get("next"), "therapist_dashboard")


# ─── Subscription Management (admins only) ─────────────────────────────────────

@therapist_required
@require_POST
def therapist_subscription_action(request, subscription_id):
    """Approve or decline a pending bank transfer. Clinical admins only."""
    if not request.user.is_clinical_admin:
        raise Http404
    sub = get_object_or_404(Subscription, id=subscription_id, status="pending")
    action = request.POST.get("action")
    plans = getattr(settings, "SUBSCRIPTION_PLANS", {})

    if action in ("approve", "confirm"):
        confirmed_plan = request.POST.get("confirmed_plan", sub.plan)
        if confirmed_plan not in plans:
            confirmed_plan = sub.plan if sub.plan in plans else "basic"
        plan_info = plans[confirmed_plan]
        now = timezone.now()

        sub.user.subscriptions.filter(status="active").update(status="expired")

        sub.plan = confirmed_plan
        sub.status = "active"
        sub.start_date = now
        sub.end_date = now + timedelta(days=plan_info.get("duration_days", 30))
        sub.sessions_allocated = plan_info.get("sessions", 0)
        sub.sessions_remaining = plan_info.get("sessions", 0)
        sub.amount = plan_info.get("price", sub.amount)
        note = request.POST.get("admin_notes", "").strip()
        sub.admin_notes = note or f"Approved by {request.user.email} on {now.strftime('%Y-%m-%d %H:%M')}"
        sub.save()
        sub.transactions.filter(status="pending").update(status="success", verified_at=now)
        create_notification(
            user=sub.user,
            notification_type="subscription",
            title="Your plan is active",
            message=f"Your {plan_info.get('name', confirmed_plan)} plan is now active.",
            link="/appointments/book/",
        )
        messages.success(
            request,
            f"Subscription activated for {sub.user.email}: "
            f"{plan_info.get('name', confirmed_plan)} with {sub.sessions_allocated} sessions.",
        )

    elif action in ("reject", "cancel", "decline"):
        sub.status = "cancelled"
        note = request.POST.get("admin_notes", "").strip()
        sub.admin_notes = note or f"Rejected by {request.user.email}"
        sub.save()
        sub.transactions.filter(status="pending").update(status="failed")
        create_notification(
            user=sub.user,
            notification_type="subscription",
            title="We couldn't confirm your payment",
            message="Your bank transfer could not be confirmed. Please contact support.",
            link="/subscribe/",
        )
        messages.info(request, f"Subscription for {sub.user.email} has been declined.")

    return safe_redirect(request, request.POST.get("next"), "therapist_dashboard")


# ─── Therapist Chat & Video Call ──────────────────────────────────────────────

@therapist_required
def therapist_chat(request, patient_id):
    patient = _patient_or_404(request.user, patient_id)

    ChatMessage.objects.filter(sender=patient, recipient=request.user, is_read=False).update(is_read=True)

    return render(request, "core/therapist/chat.html", {
        "active_page": "patients",
        "patient": patient,
        "patient_name": display_name(patient),
        "messages_list": _conversation(request.user, patient).order_by("created_at"),
        "jitsi_room": video_room_name(request.user, patient),
    })


@therapist_required
@require_POST
def therapist_chat_send(request, patient_id):
    patient = _patient_or_404(request.user, patient_id)
    content = request.POST.get("content", "").strip()[:5000]
    if content:
        ChatMessage.objects.create(sender=request.user, recipient=patient, content=content)
        create_notification(
            user=patient,
            notification_type="message",
            title=f"Message from your therapist ({display_name(request.user)})",
            message=content[:100],
            link=f"/chat/{request.user.id}/",
        )

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"status": "ok"})
    return redirect("therapist_chat", patient_id=patient_id)


@therapist_required
def therapist_chat_poll(request, patient_id):
    patient = _patient_or_404(request.user, patient_id)
    return chat_poll_response(request, request.user, patient)
