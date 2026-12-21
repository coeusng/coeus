import datetime
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import IntegrityError

from core.models import (
    OnboardingProfile,
    TherapistProfile,
    SessionNote,
    MoodEntry,
    TherapyGoal,
    ReflectionTask,
    Appointment,
    JournalEntry,
    SafetyPlan,
    Subscription,
    PaymentTransaction,
    ChatMessage,
    Assessment,
    SessionRating,
    Notification,
    TherapistAvailability,
    create_notification,
    compute_phq9_severity,
    compute_gad7_severity,
)

User = get_user_model()


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="patient@example.com",
            password="patientpassword123",
        )

    def test_coeus_user_creation_and_defaults(self):
        self.assertEqual(self.user.email, "patient@example.com")
        self.assertEqual(self.user.role, "user")
        self.assertFalse(self.user.is_therapist)
        self.assertFalse(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)
        self.assertFalse(self.user.onboarding_complete)
        self.assertTrue(self.user.check_password("patientpassword123"))
        self.assertEqual(str(self.user), "patient@example.com")

    def test_coeus_user_roles(self):
        therapist_user = User.objects.create_user(
            email="therapist@example.com",
            password="password123",
            role="therapist",
        )
        admin_user = User.objects.create_user(
            email="admin@example.com",
            password="password123",
            role="admin",
        )
        self.assertTrue(therapist_user.is_therapist)
        self.assertTrue(admin_user.is_therapist)

    def test_coeus_superuser_creation(self):
        admin = User.objects.create_superuser(
            email="super@example.com",
            password="adminpassword123",
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_user_requires_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="")

    def test_user_email_uniqueness(self):
        with self.assertRaises(IntegrityError):
            User.objects.create_user(
                email="patient@example.com",
                password="anotherpassword",
            )

    def test_onboarding_profile(self):
        profile = OnboardingProfile.objects.create(
            user=self.user,
            display_name="Jane Doe",
            age=25,
            gender="female",
            country="Nigeria",
            mood_score=3,
            has_seen_professional=False,
            current_treatment="no",
            reasons=["anxiety"],
            safety_status="safe",
            immediate_need="listen",
            risk_level="normal",
        )
        self.assertEqual(str(profile), "Onboarding: patient@example.com")
        self.assertEqual(self.user.onboarding.display_name, "Jane Doe")

    def test_therapist_profile(self):
        therapist = User.objects.create_user(
            email="dr.smith@example.com",
            password="password123",
            role="therapist",
        )
        tp = TherapistProfile.objects.create(
            user=therapist,
            bio="Licensed therapist with 10 years experience",
            credentials="MSc Clinical Psychology",
        )
        self.assertEqual(str(tp), "Therapist: dr.smith@example.com")
        self.assertTrue(tp.is_active)

    def test_session_note(self):
        therapist = User.objects.create_user(
            email="therapist@example.com",
            password="password123",
            role="therapist",
        )
        note = SessionNote.objects.create(
            therapist=therapist,
            patient=self.user,
            content="Patient reported improvement with anxiety management.",
        )
        self.assertIn("Note by therapist@example.com on patient@example.com", str(note))
        self.assertEqual(SessionNote.objects.filter(patient=self.user).count(), 1)

    def test_mood_entry_properties_and_constraints(self):
        today = datetime.date.today()
        entry = MoodEntry.objects.create(
            user=self.user,
            mood="happy",
            score=5,
            date=today,
        )
        self.assertEqual(entry.emoji, "😊")
        self.assertEqual(entry.label, "Happy")
        self.assertEqual(entry.bar_color, "#2dd4bf")
        self.assertIn("patient@example.com — happy", str(entry))

        # Test unique_together on user and date
        with self.assertRaises(IntegrityError):
            MoodEntry.objects.create(
                user=self.user,
                mood="sad",
                score=2,
                date=today,
            )

    def test_appointment_model(self):
        appt = Appointment.objects.create(
            user=self.user,
            presenting_concern="Feeling overwhelmed with work stress",
            support_type="therapy",
            appointment_date=datetime.date.today() + datetime.timedelta(days=2),
            appointment_time=datetime.time(14, 0),
        )
        self.assertEqual(appt.status, "pending")
        self.assertIn("patient@example.com — therapy (pending)", str(appt))

    def test_subscription_and_user_property(self):
        # User initially has no subscription
        self.assertFalse(self.user.has_active_subscription)
        self.assertIsNone(self.user.active_subscription)

        # Create active subscription
        sub = Subscription.objects.create(
            user=self.user,
            plan="basic",
            status="active",
            amount=25000,
            payment_method="paystack",
            reference="TEST-REF-001",
            start_date=timezone.now(),
            end_date=timezone.now() + datetime.timedelta(days=30),
            sessions_allocated=4,
            sessions_remaining=4,
        )
        self.assertTrue(self.user.has_active_subscription)
        self.assertEqual(self.user.active_subscription.id, sub.id)
        self.assertIn("patient@example.com", str(sub))

        # Test payment transaction model
        tx = PaymentTransaction.objects.create(
            user=self.user,
            subscription=sub,
            reference="TEST-REF-001",
            amount=25000,
            channel="paystack",
            status="success",
        )
        self.assertIn("TEST-REF-001 — 25000 NGN (success)", str(tx))

    def test_journal_entry_unique_together(self):
        today = datetime.date.today()
        JournalEntry.objects.create(
            user=self.user,
            content="Today was a productive day.",
            date=today,
        )
        with self.assertRaises(IntegrityError):
            JournalEntry.objects.create(
                user=self.user,
                content="Another entry today.",
                date=today,
            )

    def test_therapy_goal_and_reflection_task(self):
        today = datetime.date.today()
        goal = TherapyGoal.objects.create(
            user=self.user,
            text="Practice deep breathing daily",
            week_of=today,
        )
        self.assertIn("Practice deep breathing daily", str(goal))
        self.assertFalse(goal.completed)

        task = ReflectionTask.objects.create(
            user=self.user,
            text="Take 3 slow deep breaths.",
            task_type="exercise",
            date=today,
        )
        self.assertIn("Take 3 slow deep breaths.", str(task))
        self.assertFalse(task.completed)


class TherapistAccessControlTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.patient = User.objects.create_user(
            email="patient@example.com",
            password="password123",
            role="user",
        )
        self.therapist = User.objects.create_user(
            email="therapist@example.com",
            password="password123",
            role="therapist",
        )
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="password123",
            role="admin",
        )

    def test_anonymous_redirected_to_therapist_login(self):
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertRedirects(response, reverse("therapist_login"))

    def test_regular_user_redirected_to_therapist_login(self):
        self.client.login(username="patient@example.com", password="password123")
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertRedirects(response, reverse("therapist_login"))

    def test_therapist_allowed_access(self):
        self.client.login(username="therapist@example.com", password="password123")
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_admin_allowed_access(self):
        self.client.login(username="admin@example.com", password="password123")
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertEqual(response.status_code, 200)


class TherapistViewsTests(TestCase):
    """Portal behaviour from the clinical lead's (role "admin") point of view.
    Per-therapist scoping is covered by ClinicianScopingTests."""

    def setUp(self):
        self.client = Client()
        self.therapist = User.objects.create_user(
            email="therapist@example.com",
            password="therapistpass",
            role="admin",
        )
        self.patient = User.objects.create_user(
            email="patient1@example.com",
            password="patientpass",
            role="user",
            onboarding_complete=True,
        )
        self.onboarding = OnboardingProfile.objects.create(
            user=self.patient,
            display_name="Patient One",
            age=28,
            country="Nigeria",
            mood_score=1,
            has_seen_professional=False,
            safety_status="unsafe",
            immediate_need="crisis",
            risk_level="high",
            flagged_at=timezone.now(),
        )

    def test_therapist_login_get(self):
        response = self.client.get(reverse("therapist_login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/therapist/login.html")

    def test_therapist_login_redirect_when_already_authenticated(self):
        self.client.login(username="therapist@example.com", password="therapistpass")
        response = self.client.get(reverse("therapist_login"))
        self.assertRedirects(response, reverse("therapist_dashboard"))

    def test_therapist_login_invalid_credentials(self):
        response = self.client.post(
            reverse("therapist_login"),
            {"email": "therapist@example.com", "password": "wrongpassword"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid credentials. Please try again.")

    def test_therapist_login_patient_rejected(self):
        response = self.client.post(
            reverse("therapist_login"),
            {"email": "patient1@example.com", "password": "patientpass"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This account does not have therapist access.")

    def test_therapist_login_success(self):
        response = self.client.post(
            reverse("therapist_login"),
            {"email": "therapist@example.com", "password": "therapistpass"},
        )
        self.assertRedirects(response, reverse("therapist_dashboard"))

    def test_therapist_dashboard_content_and_stats(self):
        # Create an appointment
        Appointment.objects.create(
            user=self.patient,
            presenting_concern="Crisis concern",
            support_type="crisis",
            appointment_date=datetime.date.today() + datetime.timedelta(days=1),
            appointment_time=datetime.time(10, 0),
            status="pending",
        )

        self.client.login(username="therapist@example.com", password="therapistpass")
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_patients"], 1)
        self.assertEqual(response.context["pending_count"], 1)
        self.assertEqual(response.context["flagged_count"], 1)
        self.assertContains(response, "Patient One")
        self.assertContains(response, "patient1@example.com")

    def test_therapist_patients_directory_and_search(self):
        patient2 = User.objects.create_user(
            email="alice@example.com",
            password="password",
            role="user",
            onboarding_complete=True,
        )
        OnboardingProfile.objects.create(
            user=patient2,
            display_name="Alice Smith",
            age=32,
            country="Nigeria",
            mood_score=4,
            has_seen_professional=True,
            safety_status="safe",
            immediate_need="listen",
            risk_level="normal",
        )

        self.client.login(username="therapist@example.com", password="therapistpass")

        # Full list
        response = self.client.get(reverse("therapist_patients"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["patients"]), 2)

        # Search by display name
        response_search = self.client.get(reverse("therapist_patients"), {"q": "Alice"})
        self.assertEqual(len(response_search.context["patients"]), 1)
        self.assertEqual(response_search.context["patients"][0].email, "alice@example.com")

        # Search by email
        response_search_email = self.client.get(
            reverse("therapist_patients"), {"q": "patient1@example.com"}
        )
        self.assertEqual(len(response_search_email.context["patients"]), 1)
        self.assertEqual(response_search_email.context["patients"][0].email, "patient1@example.com")

    def test_therapist_patient_detail_view_and_confidentiality(self):
        # Patient writes a journal entry (which should remain private from therapist)
        JournalEntry.objects.create(
            user=self.patient,
            content="SUPER_CONFIDENTIAL_JOURNAL_CONTENT_12345",
            date=datetime.date.today(),
        )

        self.client.login(username="therapist@example.com", password="therapistpass")
        response = self.client.get(
            reverse("therapist_patient_detail", kwargs={"patient_id": self.patient.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Patient One")
        # Ensure confidential journal entries are NOT exposed to therapist
        self.assertNotContains(response, "SUPER_CONFIDENTIAL_JOURNAL_CONTENT_12345")

    def test_therapist_patient_detail_add_session_note(self):
        self.client.login(username="therapist@example.com", password="therapistpass")

        # Empty note submission fails with error
        response_empty = self.client.post(
            reverse("therapist_patient_detail", kwargs={"patient_id": self.patient.id}),
            {"note_content": "   "},
        )
        self.assertEqual(response_empty.status_code, 200)
        self.assertEqual(response_empty.context["note_error"], "Note content cannot be empty.")
        self.assertEqual(SessionNote.objects.count(), 0)

        # Valid note submission succeeds
        response_valid = self.client.post(
            reverse("therapist_patient_detail", kwargs={"patient_id": self.patient.id}),
            {"note_content": "Discussed grounding techniques for crisis moments."},
        )
        self.assertRedirects(
            response_valid,
            reverse("therapist_patient_detail", kwargs={"patient_id": self.patient.id}),
        )
        self.assertEqual(SessionNote.objects.count(), 1)
        note = SessionNote.objects.first()
        self.assertEqual(note.therapist, self.therapist)
        self.assertEqual(note.patient, self.patient)
        self.assertEqual(note.content, "Discussed grounding techniques for crisis moments.")

    def test_therapist_appointment_action_confirm_and_cancel(self):
        appt = Appointment.objects.create(
            user=self.patient,
            presenting_concern="Need counseling",
            support_type="therapy",
            appointment_date=datetime.date.today() + datetime.timedelta(days=1),
            appointment_time=datetime.time(11, 0),
            status="pending",
        )

        self.client.login(username="therapist@example.com", password="therapistpass")

        # GET request should be rejected (require_POST)
        get_resp = self.client.get(
            reverse("therapist_appointment_action", kwargs={"appointment_id": appt.id})
        )
        self.assertEqual(get_resp.status_code, 405)

        # Confirm action
        post_confirm = self.client.post(
            reverse("therapist_appointment_action", kwargs={"appointment_id": appt.id}),
            {
                "action": "confirm",
                "therapist_name": "Dr. Sarah",
                "next": reverse("therapist_dashboard"),
            },
        )
        self.assertRedirects(post_confirm, reverse("therapist_dashboard"))
        appt.refresh_from_db()
        self.assertEqual(appt.status, "confirmed")

        # Cancel action
        post_cancel = self.client.post(
            reverse("therapist_appointment_action", kwargs={"appointment_id": appt.id}),
            {
                "action": "cancel",
                "admin_notes": "Therapist unavailable at requested time.",
                "next": reverse("therapist_dashboard"),
            },
        )
        self.assertRedirects(post_cancel, reverse("therapist_dashboard"))
        appt.refresh_from_db()
        self.assertEqual(appt.status, "cancelled")
        self.assertEqual(appt.admin_notes, "Therapist unavailable at requested time.")

    def test_therapist_dashboard_ui_structure_and_action_buttons(self):
        # Create a confirmed appointment
        Appointment.objects.create(
            user=self.patient,
            presenting_concern="Follow-up counseling",
            support_type="therapy",
            appointment_date=datetime.date.today() + datetime.timedelta(days=1),
            appointment_time=datetime.time(15, 0),
            status="confirmed",
        )

        self.client.login(username="therapist@example.com", password="therapistpass")
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertEqual(response.status_code, 200)

        # Check page header is present
        self.assertContains(response, "Clinical Triage & Schedule Dashboard")

        # Check sidebar structure contains both navigation links
        self.assertContains(response, 'class="tp-sidebar-nav"')
        self.assertContains(response, "Dashboard")
        self.assertContains(response, "Patients")
        self.assertContains(response, "Sign out")

        # Check action buttons
        self.assertContains(response, "Cancel & Refund Quota")
        self.assertContains(response, "Clinical File →")

    def test_therapist_directory_search_clear_button(self):
        self.client.login(username="therapist@example.com", password="therapistpass")
        # Search without q should not show Clear button
        resp_no_q = self.client.get(reverse("therapist_patients"))
        self.assertNotContains(resp_no_q, "Clear</a>")

        # Search with q should show Clear button
        resp_with_q = self.client.get(reverse("therapist_patients"), {"q": "patient"})
        self.assertContains(resp_with_q, "Clear</a>")

    def test_therapist_landing_and_signin_redirects(self):
        self.client.login(username="therapist@example.com", password="therapistpass")
        # Landing redirects to therapist_dashboard
        resp_landing = self.client.get(reverse("landing"))
        self.assertRedirects(resp_landing, reverse("therapist_dashboard"))

        # Signin redirects to therapist_dashboard
        resp_signin = self.client.get(reverse("signin"))
        self.assertRedirects(resp_signin, reverse("therapist_dashboard"))

    def test_therapist_dashboard_shows_pending_bank_transfers(self):
        Subscription.objects.create(
            user=self.patient,
            plan="basic",
            status="pending",
            amount=25000,
            payment_method="bank_transfer",
            sender_name="Jane Doe",
            sender_bank="Zenith Bank",
            reference="ZEN-9988",
        )
        self.client.login(username="therapist@example.com", password="therapistpass")
        response = self.client.get(reverse("therapist_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pending Bank Transfers & Subscriptions")
        self.assertContains(response, "Jane Doe")
        self.assertContains(response, "Zenith Bank")
        self.assertContains(response, "Activate")

    def test_therapist_subscription_action_confirm_and_decline(self):
        sub = Subscription.objects.create(
            user=self.patient,
            plan="basic",
            status="pending",
            amount=25000,
            payment_method="bank_transfer",
            sender_name="Jane Doe",
            sender_bank="Zenith Bank",
            reference="ZEN-9988",
        )
        self.client.login(username="therapist@example.com", password="therapistpass")

        # Confirm
        post_confirm = self.client.post(
            reverse("therapist_subscription_action", kwargs={"subscription_id": sub.id}),
            {"action": "confirm", "admin_notes": "Transfer verified in Kuda.", "confirmed_plan": "basic"},
        )
        self.assertRedirects(post_confirm, reverse("therapist_dashboard"))
        sub.refresh_from_db()
        self.assertEqual(sub.status, "active")
        self.assertEqual(sub.sessions_remaining, 4)
        self.assertTrue(self.patient.has_active_subscription)

        # Decline / cancel
        sub2 = Subscription.objects.create(
            user=self.patient,
            plan="basic",
            status="pending",
            amount=25000,
            payment_method="bank_transfer",
            reference="ZEN-9989",
        )
        post_decline = self.client.post(
            reverse("therapist_subscription_action", kwargs={"subscription_id": sub2.id}),
            {"action": "decline", "admin_notes": "No payment received."},
        )
        self.assertRedirects(post_decline, reverse("therapist_dashboard"))
        sub2.refresh_from_db()
        self.assertEqual(sub2.status, "cancelled")
        sub.status = "expired"
        sub.save()
        self.assertFalse(self.patient.has_active_subscription)

    def test_therapist_patients_and_detail_subscription_display(self):
        self.client.login(username="therapist@example.com", password="therapistpass")
        # Patient initially has no active plan
        resp_p = self.client.get(reverse("therapist_patients"))
        self.assertContains(resp_p, "No Active Plan")

        # Activate subscription
        Subscription.objects.create(
            user=self.patient,
            plan="pro",
            status="active",
            amount=45000,
            payment_method="paystack",
            start_date=timezone.now(),
            end_date=timezone.now() + datetime.timedelta(days=30),
            sessions_allocated=8,
            sessions_remaining=8,
        )

        resp_p2 = self.client.get(reverse("therapist_patients"))
        self.assertContains(resp_p2, "Deeper")

        resp_detail = self.client.get(reverse("therapist_patient_detail", kwargs={"patient_id": self.patient.id}))
        self.assertContains(resp_detail, "Deeper")


class PatientAuthAndOnboardingTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_landing_and_privacy_pages(self):
        response_landing = self.client.get(reverse("landing"))
        self.assertEqual(response_landing.status_code, 200)

        response_privacy = self.client.get(reverse("privacy"))
        self.assertEqual(response_privacy.status_code, 200)

    def test_patient_signup_flow(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.status_code, 200)

        # Successful signup
        post_resp = self.client.post(
            reverse("signup"),
            {
                "email": "newpatient@example.com",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
                "agree_privacy": True,
            },
        )
        self.assertRedirects(post_resp, reverse("onboarding_welcome"))

        created_user = User.objects.get(email="newpatient@example.com")
        self.assertEqual(created_user.role, "user")
        self.assertFalse(created_user.onboarding_complete)

    def test_signin_page_contains_therapist_login_link(self):
        response = self.client.get(reverse("signin"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/therapist/login/")
        self.assertContains(response, "Login as Therapist / Admin")

    def test_patient_signin_and_signout(self):
        user = User.objects.create_user(
            email="existing@example.com",
            password="ValidPassword123",
            onboarding_complete=True,
        )

        login_resp = self.client.post(
            reverse("signin"),
            {"email": "existing@example.com", "password": "ValidPassword123"},
        )
        self.assertRedirects(login_resp, reverse("dashboard"))

        signout_resp = self.client.get(reverse("signout"))
        self.assertRedirects(signout_resp, reverse("landing"))

    def test_onboarding_flow_and_high_risk_flagging(self):
        user = User.objects.create_user(
            email="onboardinguser@example.com",
            password="Password123",
        )
        self.client.login(username="onboardinguser@example.com", password="Password123")

        # Step 1: Welcome POST
        step1_resp = self.client.post(reverse("onboarding_welcome"))
        self.assertRedirects(step1_resp, reverse("onboarding_about"))

        # Step 2: About POST with age < 18
        age_under_resp = self.client.post(
            reverse("onboarding_about"),
            {
                "display_name": "Minor User",
                "age": 16,
                "gender": "male",
                "country": "Nigeria",
            },
        )
        self.assertEqual(age_under_resp.status_code, 200)
        self.assertTemplateUsed(age_under_resp, "core/onboarding_age_block.html")

        # Step 2: About POST valid
        step2_resp = self.client.post(
            reverse("onboarding_about"),
            {
                "display_name": "Valid User",
                "age": 22,
                "gender": "female",
                "country": "Nigeria",
            },
        )
        self.assertRedirects(step2_resp, reverse("onboarding_checkin"))

        # Step 3: Checkin POST - high risk scenario (safety_status = unsafe)
        step3_resp = self.client.post(
            reverse("onboarding_checkin"),
            {
                "mood_score": "1",
                "has_seen_professional": "no",
                "current_treatment": "no",
                "reasons": ["health", "work_school"],
                "safety_status": "unsafe",
                "immediate_need": "crisis",
            },
        )
        self.assertRedirects(step3_resp, reverse("onboarding_crisis"))

        user.refresh_from_db()
        self.assertTrue(user.onboarding_complete)
        self.assertEqual(user.onboarding.risk_level, "high")
        self.assertIsNotNone(user.onboarding.flagged_at)


class PatientDashboardAndFeaturesTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email="patient@example.com",
            password="password123",
            onboarding_complete=True,
        )
        self.onboarding = OnboardingProfile.objects.create(
            user=self.user,
            display_name="Patient Test",
            age=24,
            country="Nigeria",
            mood_score=4,
            has_seen_professional=False,
            safety_status="safe",
            immediate_need="listen",
            risk_level="normal",
        )
        self.client.login(username="patient@example.com", password="password123")

    def test_dashboard_seeds_defaults_and_loads(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(TherapyGoal.objects.filter(user=self.user).count(), 3)
        self.assertEqual(ReflectionTask.objects.filter(user=self.user).count(), 3)

    def test_mood_checkin(self):
        response = self.client.post(
            reverse("mood_checkin"),
            {"mood": "calm"},
        )
        self.assertRedirects(response, reverse("dashboard"))
        entry = MoodEntry.objects.filter(user=self.user, date=datetime.date.today()).first()
        self.assertIsNotNone(entry)
        self.assertEqual(entry.mood, "calm")
        self.assertEqual(entry.score, 4)

    def test_goal_and_task_toggle(self):
        # Trigger seeding
        self.client.get(reverse("dashboard"))
        goal = TherapyGoal.objects.filter(user=self.user).first()
        self.assertFalse(goal.completed)

        response_goal = self.client.post(
            reverse("goal_toggle", kwargs={"goal_id": goal.id}),
        )
        self.assertRedirects(response_goal, reverse("dashboard"))
        goal.refresh_from_db()
        self.assertTrue(goal.completed)

        task = ReflectionTask.objects.filter(user=self.user).first()
        self.assertFalse(task.completed)
        response_task = self.client.post(
            reverse("task_toggle", kwargs={"task_id": task.id}),
        )
        self.assertRedirects(response_task, reverse("dashboard"))
        task.refresh_from_db()
        self.assertTrue(task.completed)

    def test_journal_save(self):
        response = self.client.post(
            reverse("journal_save"),
            {"content": "Reflecting on positive moments today."},
        )
        self.assertRedirects(response, reverse("dashboard"))
        entry = JournalEntry.objects.filter(user=self.user, date=datetime.date.today()).first()
        self.assertIsNotNone(entry)
        self.assertEqual(entry.decrypted_content, "Reflecting on positive moments today.")

    def test_safety_plan_save(self):
        response = self.client.post(
            reverse("safety_plan"),
            {
                "warning_signs": "Restlessness, pacing",
                "coping_strategies": "Box breathing, going for a walk",
                "support_people": "Sibling, Best Friend",
                "reasons_to_live": "Family, future goals",
                "safe_environment": "Quiet room without sharp items",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        plan = SafetyPlan.objects.get(user=self.user)
        self.assertEqual(plan.warning_signs, "Restlessness, pacing")
        self.assertEqual(plan.coping_strategies, "Box breathing, going for a walk")

    def test_appointment_book_redirects_if_unsubscribed(self):
        # User has no active subscription, should redirect to subscribe
        response = self.client.get(reverse("appointment_book"))
        self.assertRedirects(response, reverse("subscribe"))

        response_post = self.client.post(
            reverse("appointment_book"),
            {"presenting_concern": "Need help"},
        )
        self.assertRedirects(response_post, reverse("subscribe"))

    def test_appointment_booking(self):
        # Activate subscription first
        Subscription.objects.create(
            user=self.user,
            plan="basic",
            status="active",
            amount=25000,
            payment_method="paystack",
            start_date=timezone.now(),
            end_date=timezone.now() + datetime.timedelta(days=30),
            sessions_allocated=4,
            sessions_remaining=4,
        )

        therapist = User.objects.create_user(
            email="therapist_slot_test@example.com",
            password="docpass",
            role="therapist",
        )
        booking_date = timezone.localdate() + datetime.timedelta(days=2)
        TherapistAvailability.objects.create(
            therapist=therapist,
            day_of_week=booking_date.weekday(),
            start_time=datetime.time(9, 0),
            end_time=datetime.time(17, 0),
        )

        response = self.client.post(
            reverse("appointment_book"),
            {
                "therapist": str(therapist.id),
                "appointment_date": str(booking_date),
                "appointment_time": "14:00",
                "presenting_concern": "Need someone to speak with regarding career transitions.",
                "support_type": "therapy",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        appt = Appointment.objects.filter(user=self.user).first()
        self.assertIsNotNone(appt)
        self.assertEqual(appt.status, "pending")
        self.assertEqual(appt.support_type, "therapy")

    def test_appointment_book_get_renders_booking_form(self):
        # Activate subscription first
        Subscription.objects.create(
            user=self.user,
            plan="basic",
            status="active",
            amount=25000,
            payment_method="paystack",
            start_date=timezone.now(),
            end_date=timezone.now() + datetime.timedelta(days=30),
            sessions_allocated=4,
            sessions_remaining=4,
        )

        response = self.client.get(reverse("appointment_book"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Schedule Therapy Session")
        self.assertContains(response, "Sessions Remaining in Your Quota")

    @override_settings(PERSONAL_BANK_DETAILS={
        "bank_name": "Test Bank", "account_number": "0000000000", "account_name": "Test",
        "sort_code": "", "support_phone": "", "support_email": ""})
    def test_subscribe_page_renders_plans_and_bank_details(self):
        response = self.client.get(reverse("subscribe"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Steady")
        self.assertContains(response, "Deeper")
        self.assertContains(response, "Intensive")
        self.assertNotContains(response, "Choose Basic")
        self.assertContains(response, "0000000000")
        self.assertContains(response, "Test Bank")
        self.assertContains(response, "Paystack")

    @override_settings(ENABLE_TEST_PAYMENTS=True)
    def test_instant_test_activate(self):
        response = self.client.post(
            reverse("instant_test_activate"),
            {"plan": "basic"},
        )
        self.assertRedirects(response, reverse("appointment_book"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.has_active_subscription)
        self.assertEqual(self.user.active_subscription.plan, "basic")
        self.assertEqual(self.user.active_subscription.sessions_remaining, 4)

    def test_bank_transfer_submission(self):
        response = self.client.post(
            reverse("bank_transfer_submit"),
            {
                "plan": "basic",
                "sender_name": "Samuel Jackson",
                "sender_bank": "Access Bank",
                "reference": "ACC-998811",
            },
        )
        self.assertRedirects(response, reverse("subscribe"))
        sub = Subscription.objects.filter(user=self.user, payment_method="bank_transfer").first()
        self.assertIsNotNone(sub)
        self.assertEqual(sub.status, "pending")
        self.assertEqual(sub.sender_name, "Samuel Jackson")
        self.assertEqual(sub.sender_bank, "Access Bank")
        self.assertEqual(sub.amount, 25000)
        # Pending does not grant active access yet
        self.user.refresh_from_db()
        self.assertFalse(self.user.has_active_subscription)


class ChatAndTelehealthTests(TestCase):
    def setUp(self):
        self.patient = User.objects.create_user(
            email="patient.chat@example.com",
            password="patientpassword123",
            onboarding_complete=True,
        )
        OnboardingProfile.objects.create(
            user=self.patient,
            display_name="Chatty Client",
            age=26,
            gender="female",
            mood_score=4,
            has_seen_professional=False,
            safety_status="safe",
            immediate_need="listen",
        )
        self.therapist = User.objects.create_user(
            email="therapist.chat@example.com",
            password="therapistpassword123",
            role="therapist",
        )
        # Establish relationship via appointment
        self.appointment = Appointment.objects.create(
            user=self.patient,
            therapist=self.therapist,
            presenting_concern="Need someone to talk to",
            support_type="therapy",
            status="confirmed",
        )
        self.client_patient = Client()
        self.client_patient.force_login(self.patient)

        self.client_therapist = Client()
        self.client_therapist.force_login(self.therapist)

    def test_chat_message_model(self):
        msg = ChatMessage.objects.create(
            sender=self.patient,
            recipient=self.therapist,
            content="Hello Doctor!",
        )
        self.assertEqual(str(msg), f"{self.patient.email} → {self.therapist.email} ({msg.created_at:%H:%M})")
        self.assertFalse(msg.is_read)

    def test_client_chat_room_view(self):
        response = self.client_patient.get(reverse("chat_room", args=[self.therapist.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Licensed Clinician")
        from core.utils import video_room_name
        expected_room = video_room_name(self.patient, self.therapist)
        self.assertContains(response, expected_room)
        self.assertNotContains(response, f"coeus-session-{self.patient.id}")

    def test_client_send_message_and_notification(self):
        response = self.client_patient.post(
            reverse("chat_send", args=[self.therapist.id]),
            {"content": "I am feeling much better today!"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        msg = ChatMessage.objects.filter(sender=self.patient, recipient=self.therapist).first()
        self.assertIsNotNone(msg)
        self.assertEqual(msg.content, "I am feeling much better today!")

        # Notification generated for therapist
        notif = Notification.objects.filter(user=self.therapist, notification_type="message").first()
        self.assertIsNotNone(notif)
        self.assertIn("Chatty Client", notif.title)

    def test_therapist_chat_view_and_poll(self):
        ChatMessage.objects.create(
            sender=self.patient,
            recipient=self.therapist,
            content="Testing poll message",
        )
        response = self.client_therapist.get(reverse("therapist_chat_poll", args=[self.patient.id]))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["messages"]), 1)
        self.assertEqual(data["messages"][0]["content"], "Testing poll message")


class AssessmentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="assessment.user@example.com",
            password="password123",
            onboarding_complete=True,
        )
        self.client = Client()
        self.client.force_login(self.user)

    def test_severity_computations(self):
        self.assertEqual(compute_phq9_severity(3), "minimal")
        self.assertEqual(compute_phq9_severity(8), "mild")
        self.assertEqual(compute_phq9_severity(12), "moderate")
        self.assertEqual(compute_phq9_severity(17), "moderately_severe")
        self.assertEqual(compute_phq9_severity(22), "severe")

        self.assertEqual(compute_gad7_severity(2), "minimal")
        self.assertEqual(compute_gad7_severity(7), "mild")
        self.assertEqual(compute_gad7_severity(11), "moderate")
        self.assertEqual(compute_gad7_severity(16), "severe")

    def test_take_phq9_assessment(self):
        post_data = {f"q{i}": "1" for i in range(8)}
        post_data["q7"] = "2"
        post_data["q8"] = "0"  # item 9 (self-harm) = 0; total score = 9
        response = self.client.post(reverse("take_assessment", args=["phq9"]), post_data)
        self.assertRedirects(response, reverse("assessments"))

        assessment = Assessment.objects.filter(user=self.user, assessment_type="phq9").first()
        self.assertIsNotNone(assessment)
        self.assertEqual(assessment.total_score, 9)
        self.assertEqual(assessment.severity, "mild")
        self.assertEqual(assessment.max_score, 27)

    def test_take_gad7_assessment(self):
        post_data = {f"q{i}": "2" for i in range(7)}  # total score = 14
        response = self.client.post(reverse("take_assessment", args=["gad7"]), post_data)
        self.assertRedirects(response, reverse("assessments"))

        assessment = Assessment.objects.filter(user=self.user, assessment_type="gad7").first()
        self.assertIsNotNone(assessment)
        self.assertEqual(assessment.total_score, 14)
        self.assertEqual(assessment.severity, "moderate")


class RatingAndNotificationTests(TestCase):
    def setUp(self):
        self.patient = User.objects.create_user(
            email="rating.patient@example.com",
            password="password123",
            onboarding_complete=True,
        )
        self.therapist = User.objects.create_user(
            email="rating.therapist@example.com",
            password="password123",
            role="therapist",
        )
        self.appointment = Appointment.objects.create(
            user=self.patient,
            therapist=self.therapist,
            presenting_concern="Burnout",
            support_type="therapy",
            status="completed",
        )
        self.client = Client()
        self.client.force_login(self.patient)

    def test_rate_session(self):
        response = self.client.post(
            reverse("rate_session", args=[self.appointment.id]),
            {"rating": "5", "comment": "Life changing session!"},
        )
        self.assertRedirects(response, reverse("dashboard"))

        rating = SessionRating.objects.filter(appointment=self.appointment).first()
        self.assertIsNotNone(rating)
        self.assertEqual(rating.rating, 5)
        self.assertEqual(rating.comment, "Life changing session!")
        self.assertEqual(rating.stars_display, "★★★★★")

    def test_notification_flow(self):
        notif = create_notification(
            user=self.patient,
            notification_type="appointment",
            title="Appointment Confirmed",
            message="Your session has been scheduled.",
            link="/dashboard",
        )
        self.assertFalse(notif.is_read)

        # Count API
        res = self.client.get(reverse("notification_count"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["unread"], 1)

        # Mark read
        post_res = self.client.post(reverse("notification_read", args=[notif.id]))
        self.assertRedirects(post_res, "/dashboard")
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)


class DashboardAffirmationsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="affirmation.user@example.com",
            password="password123",
            onboarding_complete=True,
        )
        self.client = Client()
        self.client.force_login(self.user)

    def test_dashboard_renders_affirmations(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("affirmations_json", response.context)
        self.assertContains(response, "Living Affirmation")
        self.assertContains(response, "Rotates automatically every 8 seconds")




# ═══════════════════════════════════════════════════════════════════════════════
# Security & safety fixes (December 2026)
# ═══════════════════════════════════════════════════════════════════════════════

def _make_patient(email, name="Client", risk="normal"):
    user = User.objects.create_user(email=email, password="pw-Strong-123", onboarding_complete=True)
    OnboardingProfile.objects.create(
        user=user, display_name=name, age=30, country="Nigeria", mood_score=3,
        has_seen_professional=False, safety_status="safe", immediate_need="listen",
        risk_level=risk, flagged_at=timezone.now() if risk == "high" else None,
    )
    return user


def _active_sub(user, sessions=4):
    return Subscription.objects.create(
        user=user, plan="basic", status="active", amount=25000, payment_method="paystack",
        reference=f"REF-{user.id}-{Subscription.objects.count()}",
        start_date=timezone.now(), end_date=timezone.now() + datetime.timedelta(days=30),
        sessions_allocated=sessions, sessions_remaining=sessions,
    )


class ClinicianScopingTests(TestCase):
    def setUp(self):
        self.t1 = User.objects.create_user(email="t1@example.com", password="pw", role="therapist")
        self.t2 = User.objects.create_user(email="t2@example.com", password="pw", role="therapist")
        self.admin = User.objects.create_user(email="lead@example.com", password="pw", role="admin")
        self.mine = _make_patient("mine@example.com", "Mine", risk="high")
        self.other = _make_patient("other@example.com", "Other", risk="high")
        self.my_appt = Appointment.objects.create(
            user=self.mine, therapist=self.t1, presenting_concern="x", support_type="therapy", status="pending")
        self.other_appt = Appointment.objects.create(
            user=self.other, therapist=self.t2, presenting_concern="y", support_type="therapy", status="pending")
        self.c = Client()
        self.c.force_login(self.t1)

    def test_therapist_sees_only_own_clients(self):
        resp = self.c.get(reverse("therapist_patients"))
        self.assertEqual([p.email for p in resp.context["patients"]], ["mine@example.com"])
        dash = self.c.get(reverse("therapist_dashboard"))
        self.assertEqual(dash.context["flagged_count"], 1)
        self.assertEqual(list(dash.context["upcoming_appointments"]), [self.my_appt])
        self.assertEqual(self.c.get(reverse("therapist_patient_detail", args=[self.mine.id])).status_code, 200)

    def test_therapist_blocked_from_other_clients(self):
        for name in ("therapist_patient_detail", "therapist_chat", "therapist_chat_poll"):
            self.assertEqual(self.c.get(reverse(name, args=[self.other.id])).status_code, 404, name)
        self.assertEqual(
            self.c.post(reverse("therapist_chat_send", args=[self.other.id]), {"content": "hi"}).status_code, 404)
        resp = self.c.post(reverse("therapist_appointment_action", args=[self.other_appt.id]), {"action": "cancel"})
        self.assertEqual(resp.status_code, 404)
        self.other_appt.refresh_from_db()
        self.assertEqual(self.other_appt.status, "pending")

    def test_only_admin_approves_payments(self):
        sub = Subscription.objects.create(
            user=self.mine, plan="basic", status="pending", amount=25000,
            payment_method="bank_transfer", reference="BT-1")
        self.assertEqual(
            self.c.post(reverse("therapist_subscription_action", args=[sub.id]), {"action": "approve"}).status_code,
            404)
        sub.refresh_from_db()
        self.assertEqual(sub.status, "pending")

        admin = Client()
        admin.force_login(self.admin)
        admin.post(reverse("therapist_subscription_action", args=[sub.id]), {"action": "approve"})
        sub.refresh_from_db()
        self.assertEqual(sub.status, "active")

    def test_admin_sees_everyone(self):
        admin = Client()
        admin.force_login(self.admin)
        self.assertEqual(admin.get(reverse("therapist_dashboard")).context["flagged_count"], 2)
        self.assertEqual(admin.get(reverse("therapist_patient_detail", args=[self.other.id])).status_code, 200)

    def test_cancel_refunds_the_paying_subscription(self):
        sub = _active_sub(self.mine, sessions=4)
        sub.sessions_remaining = 3
        sub.save()
        self.my_appt.subscription = sub
        self.my_appt.save()
        self.c.post(reverse("therapist_appointment_action", args=[self.my_appt.id]), {"action": "cancel"})
        sub.refresh_from_db()
        self.assertEqual(sub.sessions_remaining, 4)
        # Cancelling again does not refund twice
        self.c.post(reverse("therapist_appointment_action", args=[self.my_appt.id]), {"action": "cancel"})
        sub.refresh_from_db()
        self.assertEqual(sub.sessions_remaining, 4)

    def test_external_next_is_ignored(self):
        resp = self.c.post(
            reverse("therapist_appointment_action", args=[self.my_appt.id]),
            {"action": "confirm", "next": "https://evil.example.com/phish"},
        )
        self.assertRedirects(resp, reverse("therapist_dashboard"))


class ClientSecurityTests(TestCase):
    def setUp(self):
        self.patient = _make_patient("p@example.com", "Pat")
        self.therapist = User.objects.create_user(email="doc@example.com", password="pw", role="therapist")
        self.c = Client()
        self.c.force_login(self.patient)

    def test_cannot_message_unrelated_therapist(self):
        resp = self.c.post(reverse("chat_send", args=[self.therapist.id]), {"content": "spam"})
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(ChatMessage.objects.count(), 0)
        self.assertEqual(self.c.get(reverse("chat_poll", args=[self.therapist.id])).status_code, 404)

    def test_can_reply_when_clinician_reached_out_first(self):
        ChatMessage.objects.create(sender=self.therapist, recipient=self.patient, content="Checking in")
        resp = self.c.post(reverse("chat_send", args=[self.therapist.id]), {"content": "Thanks"},
                           HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(resp.status_code, 200)

    def test_poll_rejects_bad_timestamp(self):
        Appointment.objects.create(user=self.patient, therapist=self.therapist,
                                   presenting_concern="x", support_type="therapy")
        resp = self.c.get(reverse("chat_poll", args=[self.therapist.id]), {"after": "not-a-date"})
        self.assertEqual(resp.status_code, 400)

    def test_signin_ignores_external_next(self):
        anon = Client()
        resp = anon.post(reverse("signin") + "?next=https://evil.example.com/",
                         {"email": "p@example.com", "password": "pw-Strong-123"})
        self.assertRedirects(resp, reverse("dashboard"))

    @override_settings(ENABLE_TEST_PAYMENTS=False)
    def test_test_activation_404_when_disabled(self):
        resp = self.c.post(reverse("instant_test_activate"), {"plan": "max"})
        self.assertEqual(resp.status_code, 404)
        self.assertFalse(self.patient.has_active_subscription)
        self.assertNotContains(self.c.get(reverse("subscribe")), "Instant test sandbox")

    def test_journal_rejects_future_dates(self):
        future = timezone.localdate() + datetime.timedelta(days=3)
        self.c.post(reverse("journal_save"), {"content": "from the future", "date": future.isoformat()})
        self.assertFalse(JournalEntry.objects.filter(user=self.patient).exists())

    def test_mark_all_read_requires_post(self):
        self.assertEqual(self.c.get(reverse("notification_mark_all_read")).status_code, 405)

    def test_notification_email_has_no_private_content(self):
        mail.outbox = []
        create_notification(self.patient, "message", "New message", "I feel hopeless today", "/chat/1/")
        self.assertEqual(len(mail.outbox), 1)
        self.assertNotIn("hopeless", mail.outbox[0].body)
        self.assertNotIn("hopeless", mail.outbox[0].subject)


class BookingValidationTests(TestCase):
    def setUp(self):
        self.patient = _make_patient("b@example.com")
        self.sub = _active_sub(self.patient, sessions=2)
        self.therapist = User.objects.create_user(email="slot@example.com", password="pw", role="therapist")
        self.day = timezone.localdate() + datetime.timedelta(days=3)
        TherapistAvailability.objects.create(
            therapist=self.therapist, day_of_week=self.day.weekday(),
            start_time=datetime.time(9, 0), end_time=datetime.time(12, 0))
        self.c = Client()
        self.c.force_login(self.patient)

    def book(self, day, at):
        return self.c.post(reverse("appointment_book"), {
            "therapist": self.therapist.id, "appointment_date": day.isoformat(),
            "appointment_time": at, "presenting_concern": "stress", "support_type": "therapy"})

    def test_valid_slot_books_and_links_subscription(self):
        self.assertRedirects(self.book(self.day, "10:00"), reverse("dashboard"))
        appt = Appointment.objects.get()
        self.assertEqual(appt.subscription, self.sub)
        self.sub.refresh_from_db()
        self.assertEqual(self.sub.sessions_remaining, 1)

    def test_rejects_outside_hours_past_and_double_booking(self):
        self.assertEqual(self.book(self.day, "15:00").status_code, 200)  # outside hours
        self.assertEqual(self.book(self.day, "10:30").status_code, 200)  # not on the hour grid
        past = timezone.localdate() - datetime.timedelta(days=4)
        TherapistAvailability.objects.get_or_create(
            therapist=self.therapist, day_of_week=past.weekday(), start_time=datetime.time(9, 0),
            defaults={"end_time": datetime.time(12, 0)})
        self.assertEqual(self.book(past, "10:00").status_code, 200)  # in the past
        self.assertEqual(Appointment.objects.count(), 0)

        self.book(self.day, "10:00")
        self.assertEqual(self.book(self.day, "10:00").status_code, 200)  # already taken
        self.assertEqual(Appointment.objects.count(), 1)
        self.sub.refresh_from_db()
        self.assertEqual(self.sub.sessions_remaining, 1)


class CrisisAlertTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="lead@example.com", password="pw", role="admin")
        self.patient = _make_patient("risk@example.com", "Risk")
        self.c = Client()
        self.c.force_login(self.patient)

    def test_phq9_item9_triggers_alert(self):
        mail.outbox = []
        answers = {f"q{i}": "0" for i in range(9)}
        answers["q8"] = "1"  # "thoughts that you would be better off dead…" — several days
        resp = self.c.post(reverse("take_assessment", args=["phq9"]), answers)
        self.assertRedirects(resp, reverse("onboarding_crisis"))
        self.patient.onboarding.refresh_from_db()
        self.assertEqual(self.patient.onboarding.risk_level, "high")
        self.assertTrue(Notification.objects.filter(user=self.admin, title__startswith="URGENT").exists())
        self.assertTrue(any("lead@example.com" in m.to for m in mail.outbox))
        alert = next(m for m in mail.outbox if "URGENT" in m.subject)
        self.assertNotIn("PHQ", alert.body)  # no clinical detail in email

    def test_high_risk_onboarding_triggers_alert(self):
        newbie = User.objects.create_user(email="new@example.com", password="pw-Strong-123")
        c = Client()
        c.force_login(newbie)
        session = c.session
        session["onboarding_about"] = {"display_name": "New", "age": 22, "gender": "", "country": "Nigeria"}
        session.save()
        resp = c.post(reverse("onboarding_checkin"), {
            "mood_score": "1", "has_seen_professional": "no", "current_treatment": "no",
            "reasons": ["unsure"], "safety_status": "unsafe", "immediate_need": "crisis"})
        self.assertRedirects(resp, reverse("onboarding_crisis"))
        self.assertTrue(Notification.objects.filter(user=self.admin, title__startswith="URGENT").exists())


class AccountAndPasswordTests(TestCase):
    def test_password_reset_sends_email(self):
        _make_patient("forgot@example.com")
        mail.outbox = []
        resp = self.client.post(reverse("password_reset"), {"email": "forgot@example.com"})
        self.assertRedirects(resp, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/password-reset/", mail.outbox[0].body)

    def test_account_delete(self):
        user = _make_patient("bye@example.com")
        self.client.force_login(user)
        self.client.post(reverse("account_delete"), {"password": "wrong", "confirm": "DELETE"})
        self.assertTrue(User.objects.filter(email="bye@example.com").exists())
        resp = self.client.post(reverse("account_delete"), {"password": "pw-Strong-123", "confirm": "DELETE"})
        self.assertRedirects(resp, reverse("landing"))
        self.assertFalse(User.objects.filter(email="bye@example.com").exists())


class JournalEncryptionTests(TestCase):
    def test_legacy_entries_readable_and_reencrypted(self):
        import base64, hashlib
        from cryptography.fernet import Fernet
        from core.crypto import _LEGACY_DEFAULT_SECRET, is_on_current_key

        user = _make_patient("j@example.com")
        legacy_key = base64.urlsafe_b64encode(hashlib.sha256(_LEGACY_DEFAULT_SECRET.encode()).digest())
        token = Fernet(legacy_key).encrypt(b"old secret thoughts").decode()
        entry = JournalEntry.objects.create(user=user, content=token)

        new_key = Fernet.generate_key().decode()
        with override_settings(JOURNAL_ENCRYPTION_KEYS=[new_key]):
            self.assertEqual(entry.get_content(), "old secret thoughts")
            self.assertFalse(is_on_current_key(entry.content))
            call_command("reencrypt_journals", stdout=open("/dev/null", "w"))
            entry.refresh_from_db()
            self.assertTrue(is_on_current_key(entry.content))
            self.assertEqual(entry.get_content(), "old secret thoughts")

    def test_plaintext_legacy_rows_pass_through(self):
        user = _make_patient("plain@example.com")
        entry = JournalEntry.objects.create(user=user, content="written before encryption")
        self.assertEqual(entry.get_content(), "written before encryption")


# ═══════════════════════════════════════════════════════════════════════════════
# Paystack
# ═══════════════════════════════════════════════════════════════════════════════

import hashlib as _hashlib
import hmac as _hmac
import json as _json
from unittest import mock

TEST_SK = "sk_test_unit_dummy"


def _verify_payload(reference, amount_kobo, status="success", currency="NGN"):
    return {"status": True, "data": {
        "status": status, "reference": reference, "amount": amount_kobo,
        "currency": currency, "channel": "card"}}


@override_settings(PAYSTACK_SECRET_KEY=TEST_SK, PAYSTACK_PUBLIC_KEY="pk_test_unit")
class PaystackTests(TestCase):
    def setUp(self):
        self.user = _make_patient("payer@example.com", "Payer")
        self.c = Client()
        self.c.force_login(self.user)

    def start(self, plan="pro"):
        init = {"status": True, "data": {"authorization_url": "https://checkout.paystack.com/abc",
                                         "reference": "x"}}
        with mock.patch("core.paystack._request", return_value=init) as req:
            resp = self.c.post(reverse("paystack_start"), {"plan": plan})
        sent = req.call_args[0][2]
        return resp, sent

    def test_start_redirects_to_paystack_with_kobo_amount(self):
        resp, sent = self.start("pro")
        self.assertRedirects(resp, "https://checkout.paystack.com/abc", fetch_redirect_response=False)
        self.assertEqual(sent["amount"], 4_500_000)
        self.assertEqual(sent["currency"], "NGN")
        self.assertEqual(sent["email"], "payer@example.com")
        sub = Subscription.objects.get(reference=sent["reference"])
        self.assertEqual((sub.status, sub.plan, sub.sessions_remaining), ("pending", "pro", 0))
        self.assertFalse(self.user.has_active_subscription)

    def test_callback_activates_after_verification(self):
        _, sent = self.start("pro")
        ref = sent["reference"]
        with mock.patch("core.paystack._request", return_value=_verify_payload(ref, 4_500_000)):
            resp = self.c.get(reverse("paystack_callback"), {"reference": ref})
        self.assertRedirects(resp, reverse("appointment_book"))
        sub = Subscription.objects.get(reference=ref)
        self.assertEqual((sub.status, sub.sessions_remaining), ("active", 8))
        self.assertEqual(PaymentTransaction.objects.get(reference=ref).status, "success")

    def test_amount_mismatch_does_not_activate(self):
        _, sent = self.start("max")
        ref = sent["reference"]
        with mock.patch("core.paystack._request", return_value=_verify_payload(ref, 100)):
            self.c.get(reverse("paystack_callback"), {"reference": ref})
        self.assertFalse(self.user.has_active_subscription)
        self.assertEqual(PaymentTransaction.objects.get(reference=ref).status, "failed")

    def test_abandoned_payment_is_not_activated(self):
        _, sent = self.start("basic")
        ref = sent["reference"]
        with mock.patch("core.paystack._request", return_value=_verify_payload(ref, 2_500_000, status="abandoned")):
            self.c.get(reverse("paystack_callback"), {"reference": ref})
        self.assertFalse(self.user.has_active_subscription)
        self.assertEqual(Subscription.objects.get(reference=ref).status, "cancelled")

    def test_callback_for_someone_elses_reference_is_rejected(self):
        _, sent = self.start("basic")
        other = Client()
        other.force_login(_make_patient("intruder@example.com"))
        with mock.patch("core.paystack._request") as req:
            other.get(reverse("paystack_callback"), {"reference": sent["reference"]})
        req.assert_not_called()

    def _webhook(self, body, sig=None):
        raw = _json.dumps(body).encode()
        sig = sig if sig is not None else _hmac.new(TEST_SK.encode(), raw, _hashlib.sha512).hexdigest()
        return Client().post(reverse("paystack_webhook"), data=raw, content_type="application/json",
                             HTTP_X_PAYSTACK_SIGNATURE=sig)

    def test_webhook_rejects_bad_signature(self):
        _, sent = self.start("pro")
        resp = self._webhook({"event": "charge.success", "data": {"reference": sent["reference"]}}, sig="forged")
        self.assertEqual(resp.status_code, 401)
        self.assertFalse(self.user.has_active_subscription)

    def test_webhook_activates_once_even_with_callback(self):
        _, sent = self.start("pro")
        ref = sent["reference"]
        with mock.patch("core.paystack._request", return_value=_verify_payload(ref, 4_500_000)) as req:
            self.assertEqual(self._webhook({"event": "charge.success", "data": {"reference": ref}}).status_code, 200)
            self.assertEqual(self._webhook({"event": "charge.success", "data": {"reference": ref}}).status_code, 200)
            self.c.get(reverse("paystack_callback"), {"reference": ref})
        self.assertEqual(req.call_count, 1)  # later calls short-circuit: already paid
        sub = Subscription.objects.get(reference=ref)
        self.assertEqual((sub.status, sub.sessions_remaining), ("active", 8))
        self.assertEqual(Notification.objects.filter(user=self.user, title="Your plan is active").count(), 1)

    def test_webhook_ignores_other_events_and_unknown_refs(self):
        self.assertEqual(self._webhook({"event": "transfer.success", "data": {}}).status_code, 200)
        with mock.patch("core.paystack._request") as req:
            self.assertEqual(
                self._webhook({"event": "charge.success", "data": {"reference": "PS-NOPE"}}).status_code, 200)
        req.assert_not_called()

    def test_webhook_is_csrf_exempt_and_post_only(self):
        self.assertEqual(Client(enforce_csrf_checks=True).get(reverse("paystack_webhook")).status_code, 405)

    @override_settings(PAYSTACK_SECRET_KEY="")
    def test_unconfigured_paystack_falls_back(self):
        resp = self.c.post(reverse("paystack_start"), {"plan": "pro"})
        self.assertRedirects(resp, reverse("subscribe"))
        self.assertContains(self.c.get(reverse("subscribe")), "Card payments coming soon")


class LandingPageBriefTests(TestCase):
    """Homepage copy from the Dec 2026 developer brief."""

    def test_landing_copy(self):
        resp = self.client.get(reverse("landing"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        for text in [
            "Mental Health Support within reach",
            "Help is not a last resort. It is a starting point. Make your “I’m Fine” real.",
            "Keep it simple",
            "Access to licensed professionals",
            "Dignified clinical continuity",
            "Choose the pace that suits you",
            "Choose Steady", "Choose Deeper →", "Choose Intensive",
            "Need help right now?",
            'href="tel:+2348107094426"',
            "Call +234 810 709 4426",
            "Questions",
            "Start with one honest sentence.",
            "mailto:coeusng2026@gmail.com",
        ]:
            self.assertIn(text, html)
        import re
        body = html.split("<body", 1)[1]
        visible = re.sub(r"<!--.*?-->|<[^>]+>", " ", body, flags=re.S)
        self.assertNotIn("coeus.ng", body)
        for gone in ["coeus.ng", "0800", "Pidgin", "Yorùbá", "Igbo", "Hausa", "Lagos",
                     "Abuja", "Ibadan", "Port Harcourt", "Choose Basic", "Choose Pro",
                     "Choose Max", "Total mental wellness", "—", "!"]:
            self.assertNotIn(gone, visible, gone)
        self.assertEqual(html.count('class="faq-item"'), 5)
