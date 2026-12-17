from django.core.management.base import BaseCommand, CommandError

from core.models import CoeusUser, TherapistProfile


class Command(BaseCommand):
    help = "Set a user's role: user, therapist or admin. Optionally set a clinician's display name."

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("role", choices=[c[0] for c in CoeusUser.ROLE_CHOICES])
        parser.add_argument("--name", default="", help='Display name for clinicians, e.g. "Dr. Ada Obi"')

    def handle(self, email, role, name="", **options):
        try:
            user = CoeusUser.objects.get(email=email.lower())
        except CoeusUser.DoesNotExist:
            raise CommandError(f"No user with email {email}")
        user.role = role
        user.save(update_fields=["role"])
        if role in ("therapist", "admin"):
            profile, _ = TherapistProfile.objects.get_or_create(user=user)
            if name:
                profile.display_name = name
                profile.save(update_fields=["display_name"])
        self.stdout.write(self.style.SUCCESS(f"{user.email} is now '{role}'."))
