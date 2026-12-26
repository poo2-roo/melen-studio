from pathlib import Path
import os
from urllib.parse import urlsplit
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
load_dotenv(PROJECT_ROOT / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "local-development-only")


def debug_enabled_from_environment(environ):
    return environ.get("DJANGO_DEBUG", "1") == "1" and environ.get("VERCEL") != "1"


DEBUG = debug_enabled_from_environment(os.environ)


def allowed_hosts_from_environment(environ):
    hosts = [
        host.strip().lower()
        for host in environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
        if host.strip()
    ]
    for name in ("VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
        value = environ.get(name, "").strip()
        if value:
            host = urlsplit(value if "://" in value else "//" + value).hostname
            if host:
                hosts.append(host.lower())
    return list(dict.fromkeys(hosts))


ALLOWED_HOSTS = allowed_hosts_from_environment(os.environ)
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles", "store",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware", "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR / "templates"],"APP_DIRS":True,
    "OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
if os.environ.get("DATABASE_URL"):
    from urllib.parse import urlparse, unquote, parse_qs
    url = urlparse(os.environ["DATABASE_URL"])
    DATABASES = {"default":{"ENGINE":"django.db.backends.postgresql","NAME":url.path.lstrip("/"),
        "USER":unquote(url.username or ""),"PASSWORD":unquote(url.password or ""),"HOST":url.hostname,
        "PORT":url.port or 5432,"OPTIONS":{"sslmode":parse_qs(url.query).get("sslmode",["require"])[0]}}}
else:
    DATABASES = {"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR / "db.sqlite3"}}
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
LANGUAGE_CODE = "fr-fr"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
JWT_SIGNING_KEY = os.environ.get("JWT_SIGNING_KEY", SECRET_KEY)
JWT_ACCESS_MINUTES = 15
JWT_REFRESH_DAYS = 14
JWT_CHALLENGE_MINUTES = 5
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

# Product releases use R2 when a bucket is configured, and local storage otherwise.
MEDIA_ROOT = BASE_DIR / "uploads"
MEDIA_URL = "/uploads/"
R2_VARIABLES = ("R2_BUCKET_NAME", "R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")
r2_config = {name: os.environ.get(name, "").strip() for name in R2_VARIABLES}
R2_BUCKET_NAME = r2_config["R2_BUCKET_NAME"]
if any(r2_config.values()):
    missing = [name for name, value in r2_config.items() if not value]
    if missing:
        from django.core.exceptions import ImproperlyConfigured
        raise ImproperlyConfigured("Variables R2 manquantes : " + ", ".join(missing))
    release_backend = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": R2_BUCKET_NAME,
            "endpoint_url": "https://" + r2_config["R2_ACCOUNT_ID"] + ".r2.cloudflarestorage.com",
            "access_key": r2_config["R2_ACCESS_KEY_ID"],
            "secret_key": r2_config["R2_SECRET_ACCESS_KEY"],
            "region_name": "auto",
            "default_acl": None,
            "file_overwrite": False,
            "querystring_auth": True,
            "querystring_expire": 900,
        },
    }
else:
    release_backend = {"BACKEND": "django.core.files.storage.FileSystemStorage"}
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    "releases": release_backend,
}
