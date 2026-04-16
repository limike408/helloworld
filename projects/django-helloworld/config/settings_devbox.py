"""Devbox: SQLite instead of MySQL (upstream settings unchanged in git)."""
from .settings import *  # noqa: F403, F401

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db_devbox.sqlite3",
    }
}
