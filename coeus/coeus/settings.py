"""
COEUS settings.

All secrets and environment-specific values come from environment variables.
For local development, put them in `coeus/.env` (see `.env.example`); that
file is git-ignored and is loaded automatically below.
"""
import os
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:  # python-dotenv is optional; real env vars still work
    pass


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def env_list(name, default=""):
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


TESTING = "test" in sys.argv

# ─── Core ─────────────────────────────────────────────────────────────────────

DEBUG = env_bool("DEBUG", False)

SECRET_KEY = os.environ.get("SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG or TESTING:
        SECRET_KEY = "dev-only-insecure-key-do-not-use-in-production"
    else:
        raise ImproperlyConfigured("SECRET_KEY must be set in the environment when DEBUG is off.")

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1" if (DEBUG or TESTING) else "")
if TESTING:
    ALLOWED_HOSTS.append("testserver")

CSRF_TRUSTED_ORIGINS = env_list(
    "CSRF_TRUSTED_ORIGINS",
    "http://localhost:8000,http://127.0.0.1:8000" if DEBUG else "",
)

# Public base URL of the app, used to build absolute links in emails.
SITE_URL = os.environ.get("SITE_URL", "http://127.0.0.1:8000").rstrip("/")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "coeus.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "coeus.wsgi.application"

# ─── Database ─────────────────────────────────────────────────────────────────
# DATABASE_URL examples:
#   sqlite:///db.sqlite3                      (local development)
#   postgresql://user:pass@host:5432/dbname   (production)
# There is deliberately no remote default: without DATABASE_URL the app uses
# the local SQLite file, so a missing variable can never point at production.

if TESTING:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
else:
    _db_url = os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
    _is_postgres = _db_url.startswith(("postgres://", "postgresql://"))
    DATABASES = {
        "default": dj_database_url.parse(
            _db_url,
            conn_max_age=int(os.environ.get("DB_CONN_MAX_AGE", "60")),
            ssl_require=_is_postgres and env_bool("DB_SSL_REQUIRE", True),
        )
    }

AUTH_USER_MODEL = "core.CoeusUser"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True

# ─── Static files ─────────────────────────────────────────────────────────────

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
WHITENOISE_USE_FINDERS = DEBUG or TESTING

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/signin"
LOGIN_REDIRECT_URL = "/dashboard"
LOGOUT_REDIRECT_URL = "/"

# ─── Security (production) ────────────────────────────────────────────────────

if not DEBUG and not TESTING:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    # Start modest; raise to 31536000 (1 year) once HTTPS is confirmed stable.
    SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "86400"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool("SECURE_HSTS_INCLUDE_SUBDOMAINS", False)
    # Leave off if the host (e.g. cPanel "Force HTTPS") already redirects.
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", False)
    if env_bool("TRUST_X_FORWARDED_PROTO", False):
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 60 * 60 * 24 * 14  # two weeks

# ─── Journal encryption ───────────────────────────────────────────────────────
# JOURNAL_ENCRYPTION_KEYS: comma-separated Fernet keys. The FIRST key encrypts
# new entries; all keys are tried for decryption, which allows key rotation.
# Generate one with:
#   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Entries written before this setting existed were encrypted with a key derived
# from the SECRET_KEY of the time; core.crypto still reads those, and
# `python manage.py reencrypt_journals` moves them onto the new key.

JOURNAL_ENCRYPTION_KEYS = env_list("JOURNAL_ENCRYPTION_KEYS")
if not JOURNAL_ENCRYPTION_KEYS and not (DEBUG or TESTING):
    raise ImproperlyConfigured("JOURNAL_ENCRYPTION_KEYS must be set when DEBUG is off.")

# Old SECRET_KEY values whose derived keys may have encrypted existing entries.
JOURNAL_LEGACY_SECRET_KEYS = env_list("JOURNAL_LEGACY_SECRET_KEYS")

# ─── Email (Resend) ───────────────────────────────────────────────────────────
# With RESEND_API_KEY set, mail goes through Resend's HTTPS API (works on hosts
# that block outbound SMTP). Without it, mail is printed to the console in
# development and silently dropped otherwise.

RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
if RESEND_API_KEY:
    EMAIL_BACKEND = "core.email_backends.ResendEmailBackend"
elif DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
elif TESTING:
    EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"

DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "COEUS <no-reply@localhost>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL
EMAIL_TIMEOUT = 10

# People who receive server error reports: "Name <email>, Name2 <email2>"
ADMINS = [
    (addr.split("<")[0].strip() or addr, addr.split("<")[-1].rstrip(">").strip())
    for addr in env_list("ADMINS")
]

# Emails that receive urgent crisis alerts (high-risk onboarding, PHQ-9 item 9).
# Users with role "admin" also receive an in-app notification and an email.
CRISIS_ALERT_EMAILS = env_list("CRISIS_ALERT_EMAILS")

# ─── Logging ──────────────────────────────────────────────────────────────────

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
        "mail_admins": {
            "class": "django.utils.log.AdminEmailHandler",
            "level": "ERROR",
            "filters": ["require_debug_false"],
        },
    },
    "filters": {"require_debug_false": {"()": "django.utils.log.RequireDebugFalse"}},
    "root": {"handlers": ["console"], "level": os.environ.get("LOG_LEVEL", "INFO")},
    "loggers": {
        "django.request": {"handlers": ["console", "mail_admins"], "level": "ERROR", "propagate": False},
        "core": {"handlers": ["console", "mail_admins"], "level": "INFO", "propagate": False},
    },
}

# ─── Payments & Subscriptions ─────────────────────────────────────────────────

PAYSTACK_PUBLIC_KEY = os.environ.get("PAYSTACK_PUBLIC_KEY", "")
PAYSTACK_SECRET_KEY = os.environ.get("PAYSTACK_SECRET_KEY", "")

# The one-click "simulate payment" button. Never enable in production.
ENABLE_TEST_PAYMENTS = env_bool("ENABLE_TEST_PAYMENTS", False) and (DEBUG or TESTING)

PERSONAL_BANK_DETAILS = {
    "bank_name": os.environ.get("BANK_NAME", ""),
    "account_number": os.environ.get("BANK_ACCOUNT_NUMBER", ""),
    "account_name": os.environ.get("BANK_ACCOUNT_NAME", ""),
    "sort_code": os.environ.get("BANK_SORT_CODE", ""),
    "support_phone": os.environ.get("SUPPORT_PHONE", ""),
    "support_email": os.environ.get("SUPPORT_EMAIL", ""),
}

SUBSCRIPTION_PLANS = {
    "basic": {
        "id": "basic",
        "name": "Basic",
        "price": 25000,
        "duration_days": 30,
        "sessions": 4,
        "tagline": "Four private conversations a month for steady, personal support.",
        "features": [
            "4 individual sessions a month",
            "Direct appointment scheduling",
            "Encrypted private reflection journal",
            "Discreet personal safety plan",
        ],
    },
    "pro": {
        "id": "pro",
        "name": "Pro",
        "price": 45000,
        "duration_days": 30,
        "sessions": 8,
        "popular": True,
        "tagline": "Eight private conversations a month for deeper, ongoing guidance.",
        "features": [
            "8 individual sessions a month",
            "Twice-weekly session rhythm",
            "Priority clinician matching",
            "Encrypted private reflection journal",
            "Personal safety plan with direct check-ins",
        ],
    },
    "max": {
        "id": "max",
        "name": "Max",
        "price": 65000,
        "duration_days": 30,
        "sessions": 12,
        "tagline": "Twelve private conversations a month for comprehensive, intensive care.",
        "features": [
            "12 individual sessions a month",
            "Flexible, comprehensive scheduling",
            "Dedicated lead clinician partnership",
            "Encrypted private reflection journal",
            "Full personal care toolkit access",
        ],
    },
}
