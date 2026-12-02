from .settings import *

# Isolated database for automated tests.
# The real MySQL demo database is not touched.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Keep automated tests fast.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# Do not send/print real e-mails during tests.
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Reduce log noise while running the test suite.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "null": {
            "class": "logging.NullHandler",
        }
    },
    "root": {
        "handlers": ["null"],
        "level": "CRITICAL",
    },
}
