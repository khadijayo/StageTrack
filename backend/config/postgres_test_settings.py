"""PostgreSQL integration-test settings isolated from development/production DBs.

Run with: python manage.py test --settings=config.postgres_test_settings

Django creates and destroys only the dedicated database named below. Credentials
come from environment variables (or the backend .env loaded by base settings).
The host must be loopback so this configuration cannot target Render or another
remote database.
"""
import os

from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403


if IS_PRODUCTION:  # noqa: F405
    raise ImproperlyConfigured("PostgreSQL integration tests cannot run with DJANGO_ENV=production.")

test_db_host = os.getenv("STAGETRACK_TEST_DB_HOST", os.getenv("DB_HOST", "localhost")).strip().lower()
if test_db_host not in {"localhost", "127.0.0.1", "::1"}:
    raise ImproperlyConfigured(
        "PostgreSQL integration tests require a loopback STAGETRACK_TEST_DB_HOST/DB_HOST."
    )

test_db_user = os.getenv("STAGETRACK_TEST_DB_USER", os.getenv("DB_USER", "")).strip()
test_db_password = os.getenv("STAGETRACK_TEST_DB_PASSWORD", os.getenv("DB_PASSWORD", ""))
if not test_db_user:
    raise ImproperlyConfigured("Set STAGETRACK_TEST_DB_USER or DB_USER for PostgreSQL integration tests.")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        # Django uses this existing maintenance DB only to create the dedicated
        # test DB; application migrations/data are never applied here.
        "NAME": "postgres",
        "USER": test_db_user,
        "PASSWORD": test_db_password,
        "HOST": test_db_host,
        "PORT": os.getenv("STAGETRACK_TEST_DB_PORT", os.getenv("DB_PORT", "5432")),
        "CONN_MAX_AGE": 0,
        "TEST": {"NAME": "test_stagetrack_test"},
    }
}
