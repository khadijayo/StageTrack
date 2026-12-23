"""Isolated, in-memory SQLite settings for running tests without PG create-db rights."""
from .settings import *  # noqa: F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Fast, test-only password hashing keeps the API suite focused on behavior.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
