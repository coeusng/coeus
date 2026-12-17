from django.core.management.base import BaseCommand
from django.db import transaction

from core.crypto import FERNET_TOKEN_PREFIX, decrypt_text, encrypt_text, is_on_current_key
from core.models import JournalEntry


class Command(BaseCommand):
    help = (
        "Re-encrypt every journal entry with the current primary key "
        "(first of JOURNAL_ENCRYPTION_KEYS). Safe to run repeatedly."
    )

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Report only; change nothing.")

    def handle(self, *args, dry_run=False, **options):
        moved = current = failed = 0
        for entry in JournalEntry.objects.all().iterator():
            if is_on_current_key(entry.content):
                current += 1
                continue
            plaintext = decrypt_text(entry.content)
            if entry.content.startswith(FERNET_TOKEN_PREFIX) and plaintext.startswith("[This entry could not be decrypted"):
                failed += 1
                self.stderr.write(f"Could not decrypt entry {entry.pk}; left unchanged.")
                continue
            moved += 1
            if not dry_run:
                with transaction.atomic():
                    JournalEntry.objects.filter(pk=entry.pk).update(content=encrypt_text(plaintext))

        verb = "Would re-encrypt" if dry_run else "Re-encrypted"
        self.stdout.write(self.style.SUCCESS(
            f"{verb} {moved} entries; {current} already on the current key; {failed} undecryptable."
        ))
