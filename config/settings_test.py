"""Settings for the tests: an in-memory database and no real keys."""

import os

# Set before the main settings load, so a local .env can't replace them.
os.environ.update({
    'SECRET_KEY': 'test-only-key-that-is-long-enough-for-signing',
    'DEBUG': 'False',
    'DB_NAME': 'unused',
    'DB_USER': 'unused',
    'DB_PASSWORD': 'unused',
    'DB_HOST': 'unused',
    'DB_PORT': '5432',
    'CLOUDINARY_CLOUD_NAME': 'test',
    'CLOUDINARY_API_KEY': 'test',
    'CLOUDINARY_SECRET_KEY': 'test',
})

from .settings import *  # noqa: E402,F401,F403

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
