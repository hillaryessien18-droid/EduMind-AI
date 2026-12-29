"""Django settings for EduMind AI.

All secrets come from environment variables (see .env.example).
Local development defaults to SQLite so it runs comfortably on an 8 GB laptop;
set DATABASE_URL to a PostgreSQL URL in production.
"""
from datetime import timedelta
from pathlib import Path
import os
import sys
from urllib.parse import quote

from corsheaders.defaults import default_headers as cors_default_headers

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-only-insecure-key-change-me")
# Off unless asked for: a missing variable must never show tracebacks to visitors.
DEBUG = env_bool("DJANGO_DEBUG", False)
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

if not DEBUG and SECRET_KEY.startswith("dev-only"):
    raise RuntimeError("Set DJANGO_SECRET_KEY in production.")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "drf_spectacular",
    # Local
    "accounts",
    "courses",
    "quizzes",
    "tutor",
    "payments",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "edumind.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "edumind.wsgi.application"

# PostgreSQL from its separate POSTGRES_* settings; otherwise DATABASE_URL (how Render and CI
# hand over a database); with neither, local SQLite. dj_database_url.config() would treat an
# empty DATABASE_URL as set and return an empty config, so it is parsed by hand.
if os.getenv("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("POSTGRES_DB"),
            "USER": os.getenv("POSTGRES_USER", ""),
            "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
            "HOST": os.getenv("POSTGRES_HOST", "localhost"),
            "PORT": os.getenv("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": 600,
            "OPTIONS": {"sslmode": os.getenv("POSTGRES_SSLMODE")} if os.getenv("POSTGRES_SSLMODE") else {},
        }
    }
else:
    DATABASES = {
        "default": dj_database_url.parse(
            os.getenv("DATABASE_URL") or f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
            conn_max_age=600,
        )
    }

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
# Lesson resources (session files) for enrolled students: never served from MEDIA_URL.
PRIVATE_MEDIA_ROOT = Path(os.getenv("PRIVATE_MEDIA_ROOT", BASE_DIR / "private_media"))
TESTING = "test" in sys.argv[1:2]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Uploads: keep files small and typed (see courses.validators).
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "5"))
DATA_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_SIZE_MB * 1024 * 1024
# Session files students download (PDF slides, worksheets, code...). Cloudinary's free plan caps
# raw files at 10 MB, so that's the default; raise it on a paid plan.
LESSON_RESOURCE_MAX_MB = int(os.getenv("LESSON_RESOURCE_MAX_MB", "10"))
LESSON_RESOURCES_PER_LESSON = int(os.getenv("LESSON_RESOURCES_PER_LESSON", "20"))
# How long a download link stays valid.
LESSON_RESOURCE_LINK_SECONDS = 300

# --- REST framework -------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "edumind.pagination.StandardPagination",
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "30/minute",
        "user": "240/minute",
        "ai": os.getenv("AI_RATE_LIMIT", "20/minute"),
        "email": "5/hour",
    },
}

# Production answers in JSON only, so browsers get no HTML explorer of the API.
if not DEBUG:
    REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = ["rest_framework.renderers.JSONRenderer"]

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "EduMind AI API",
    "DESCRIPTION": "Learn Smarter. Grow Faster. Achieve More.",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# --- CORS / CSRF -----------------------------------------------------------
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", "http://localhost:5173")
# Idempotency-Key: sent with lesson-file uploads so a retried upload isn't stored twice.
CORS_ALLOW_HEADERS = (*cors_default_headers, "idempotency-key")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS", "http://localhost:5173")

# --- Production security ---------------------------------------------------
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_CONTENT_TYPE_NOSNIFF = True
    STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
    }

# --- Media storage ---------------------------------------------------------
# With Cloudinary credentials uploads go to Cloudinary; without them they stay in MEDIA_ROOT.
# Give either CLOUDINARY_URL (cloudinary://<key>:<secret>@<cloud name>) or its three parts.
# Tests always use the local disk so they never upload.
CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME", "")
CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY", "")
CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET", "")
CLOUDINARY_URL = os.getenv("CLOUDINARY_URL", "")
if not CLOUDINARY_URL and CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET:
    CLOUDINARY_URL = f"cloudinary://{quote(CLOUDINARY_API_KEY, safe='')}:{quote(CLOUDINARY_API_SECRET, safe='')}@{CLOUDINARY_CLOUD_NAME}"
    # The Cloudinary SDK reads its credentials from this variable.
    os.environ["CLOUDINARY_URL"] = CLOUDINARY_URL
if CLOUDINARY_URL and "test" not in sys.argv[1:2]:
    STORAGES = {
        **globals().get("STORAGES", {"staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}}),
        "default": {"BACKEND": "edumind.storage.CloudinaryMediaStorage"},
    }

# --- AI provider -----------------------------------------------------------
# "gemini" (default), "mistral" and "groq" have free tiers; "anthropic" is Claude, paid per token.
# The free providers speak the OpenAI-compatible API and read <PROVIDER>_API_KEY, <PROVIDER>_MODEL
# and <PROVIDER>_BASE_URL, so another compatible API only needs a new entry here.
OPENAI_COMPATIBLE_PROVIDERS = {
    # The free tier often overloads one model while others answer, so list fallbacks.
    # The "-latest" aliases track Google's current models, so they survive renames.
    "gemini": (
        "https://generativelanguage.googleapis.com/v1beta/openai",
        "gemini-3-flash-preview,gemini-flash-latest,gemini-flash-lite-latest",
    ),
    "mistral": ("https://api.mistral.ai/v1", "mistral-small-latest"),
    "groq": ("https://api.groq.com/openai/v1", "llama-3.3-70b-versatile"),
}
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").lower()
_base_url, _model = OPENAI_COMPATIBLE_PROVIDERS.get(AI_PROVIDER, ("", ""))
AI_API_KEY = os.getenv(f"{AI_PROVIDER.upper()}_API_KEY", "")
AI_BASE_URL = os.getenv(f"{AI_PROVIDER.upper()}_BASE_URL", _base_url).rstrip("/")
# <PROVIDER>_MODEL may list fallbacks, comma-separated: tried in order when one is busy or retired.
AI_MODELS = [m.strip() for m in os.getenv(f"{AI_PROVIDER.upper()}_MODEL", _model).split(",") if m.strip()]
AI_MODEL = AI_MODELS[0] if AI_MODELS else ""
AI_TIMEOUT_SECONDS = float(os.getenv("AI_TIMEOUT_SECONDS", "60"))
AI_MAX_RETRIES = int(os.getenv("AI_MAX_RETRIES", "2"))

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-opus-5-5")
# low | medium | high | xhigh | max: higher is more thorough but slower and costlier.
ANTHROPIC_EFFORT = os.getenv("ANTHROPIC_EFFORT", "low")
# USD per 1M tokens, used for cost estimates in AIUsageLog.
ANTHROPIC_INPUT_COST_PER_M = float(os.getenv("ANTHROPIC_INPUT_COST_PER_M", "4.00"))
ANTHROPIC_OUTPUT_COST_PER_M = float(os.getenv("ANTHROPIC_OUTPUT_COST_PER_M", "20.00"))

# --- Email -----------------------------------------------------------------
# Every message goes to the address the user registered with. BREVO_API_KEY sends through
# Brevo's HTTPS API (works where SMTP ports are blocked, e.g. Render's free plan) and takes
# priority; otherwise SMTP once EMAIL_HOST is set. Without either, emails are printed to the
# console so local development needs no mail server.
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
if BREVO_API_KEY:
    EMAIL_BACKEND = "edumind.brevo_email.BrevoEmailBackend"
else:
    EMAIL_BACKEND = os.getenv("EMAIL_BACKEND") or (
        "django.core.mail.backends.smtp.EmailBackend" if EMAIL_HOST
        else "django.core.mail.backends.console.EmailBackend"
    )
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
# Port 587 uses STARTTLS (EMAIL_USE_TLS); port 465 uses implicit SSL (EMAIL_USE_SSL). Set only one.
EMAIL_USE_SSL = env_bool("EMAIL_USE_SSL", False)
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", not EMAIL_USE_SSL)
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "EduMind AI <no-reply@edumind.ai>")
# Links in emails and payment redirects point here (no trailing slash).
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")

# --- Payments --------------------------------------------------------------
# Course prices are stored and charged in this currency on every gateway. NGN is Flutterwave's
# native currency; keep the frontend's VITE_CURRENCY the same so prices display correctly.
PAYMENT_CURRENCY = os.getenv("PAYMENT_CURRENCY", "NGN")
FLUTTERWAVE_SECRET_KEY = os.getenv("FLUTTERWAVE_SECRET_KEY", "")
# The "secret hash" set in the Flutterwave dashboard; sent back in each webhook's verif-hash header.
FLUTTERWAVE_WEBHOOK_HASH = os.getenv("FLUTTERWAVE_WEBHOOK_HASH", "")
PAYPAL_CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID", "")
PAYPAL_CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET", "")
PAYPAL_MODE = os.getenv("PAYPAL_MODE", "sandbox")  # sandbox | live
# Bank transfer is offered only when an account number is set.
BANK_TRANSFER = {
    "bank_name": os.getenv("BANK_NAME", ""),
    "account_name": os.getenv("BANK_ACCOUNT_NAME", ""),
    "account_number": os.getenv("BANK_ACCOUNT_NUMBER", ""),
    "swift_code": os.getenv("BANK_SWIFT_CODE", ""),
    "instructions": os.getenv(
        "BANK_TRANSFER_INSTRUCTIONS",
        "Use your payment reference as the transfer narration so we can match it.",
    ),
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
