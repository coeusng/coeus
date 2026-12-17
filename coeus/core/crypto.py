"""Journal encryption with key rotation.

New entries are encrypted with the first key in settings.JOURNAL_ENCRYPTION_KEYS.
Decryption tries every configured key, then keys derived from old SECRET_KEY
values (the scheme used before dedicated keys existed), so existing entries stay
readable until `manage.py reencrypt_journals` moves them onto the current key.
"""
import base64
import hashlib
import logging

from cryptography.fernet import Fernet, InvalidToken, MultiFernet
from django.conf import settings

logger = logging.getLogger(__name__)

# The SECRET_KEY that shipped as the hard-coded default before December 2026.
# If production never overrode it, existing journal entries were encrypted with
# a key derived from it. Kept ONLY to decrypt those entries; it is public, so
# re-encrypt (manage.py reencrypt_journals) and then nothing depends on it.
_LEGACY_DEFAULT_SECRET = "django-insecure-^&2$6ewpame$&5t=r8r_4h@*5ev&qpoeth^ou)k1wvx8bw=nni"

FERNET_TOKEN_PREFIX = "gAAAAA"


def _derived_key(secret):
    return base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())


def _primary_keys():
    keys = [k.encode() for k in getattr(settings, "JOURNAL_ENCRYPTION_KEYS", [])]
    if not keys:
        # Development / tests only — settings refuses to start without keys in production.
        keys = [_derived_key(settings.SECRET_KEY)]
    return keys


def _legacy_keys():
    secrets = list(getattr(settings, "JOURNAL_LEGACY_SECRET_KEYS", []))
    secrets += [settings.SECRET_KEY, _LEGACY_DEFAULT_SECRET]
    return [_derived_key(s) for s in dict.fromkeys(secrets)]


def get_fernet():
    keys = _primary_keys() + [k for k in _legacy_keys() if k not in _primary_keys()]
    return MultiFernet([Fernet(k) for k in keys])


def encrypt_text(plaintext):
    if not plaintext:
        return ""
    return get_fernet().encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_text(token):
    if not token:
        return ""
    if not token.startswith(FERNET_TOKEN_PREFIX):
        # Legacy rows saved before encryption existed are plain text.
        return token
    try:
        return get_fernet().decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        logger.error("Journal entry could not be decrypted with any configured key.")
        return "[This entry could not be decrypted. Please contact support.]"


def is_on_current_key(token):
    """True if the token was encrypted with the current primary key."""
    if not token or not token.startswith(FERNET_TOKEN_PREFIX):
        return False
    try:
        Fernet(_primary_keys()[0]).decrypt(token.encode("utf-8"))
        return True
    except InvalidToken:
        return False
