import os

from django.core.exceptions import ImproperlyConfigured


def required(key):
    value = os.environ.get(key)
    if not value:
        raise ImproperlyConfigured(f"Falta la variable {key}")
    return value


SECRET_KEY = required("DJANGO_SECRET_KEY")
DEBUG = os.getenv("DJANGO_DEBUG") == "1"
ALLOW_TEST_PAYMENTS = os.getenv("ALLOW_TEST_PAYMENTS") == "1"
if DEBUG and SECRET_KEY.startswith("local-only"):
    from pathlib import Path

    from django.core.management.utils import get_random_secret_key

    development_key = Path(__file__).resolve().parents[1] / ".env.django-key"
    if not development_key.exists():
        with development_key.open("x", encoding="utf8") as output:
            output.write(get_random_secret_key())
    SECRET_KEY = development_key.read_text(encoding="utf8").strip()
if not DEBUG and SECRET_KEY.startswith("local-only"):
    raise ImproperlyConfigured("Usa una clave propia fuera de desarrollo")
ALLOWED_HOSTS = required("DJANGO_ALLOWED_HOSTS").split(",")
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "rest_framework",
    "drf_spectacular",
    "accounts",
    "subscriptions",
    "wishes",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "HOST": os.getenv("MYSQL_HOST", "db"),
        "PORT": os.getenv("MYSQL_PORT", "3306"),
        "NAME": required("MYSQL_DATABASE"),
        "USER": required("MYSQL_USER"),
        "PASSWORD": required("MYSQL_PASSWORD"),
        "OPTIONS": {"charset": "utf8mb4", "connect_timeout": 3},
    }
}
AUTH_USER_MODEL = "accounts.Account"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher"]
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = "Lax"
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}
MEDIA_ROOT = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".private-media")
USE_TZ = True
TIME_ZONE = "UTC"
LANGUAGE_CODE = "es-cl"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
PUBLIC_ORIGIN = os.getenv("PUBLIC_ORIGIN", "http://localhost:8080").rstrip("/")
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", "django.core.mail.backends.filebased.EmailBackend")
EMAIL_FILE_PATH = os.path.abspath(os.getenv("EMAIL_FILE_PATH", "../.local-mail"))
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "Lista de Deseos <cuentas@localhost>")
EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = True
EMAIL_TIMEOUT = 8
SESSION_COOKIE_AGE = 12 * 3600
CSRF_FAILURE_VIEW = "accounts.api.csrf_failure"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name}
    for name in (
        "CommonPasswordValidator",
        "NumericPasswordValidator",
        "UserAttributeSimilarityValidator",
    )
] + [
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    }
]
