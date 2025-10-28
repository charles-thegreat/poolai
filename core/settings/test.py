"""
Django test settings for beelistic project.
"""

from core.settings.settings import *  # Import all base settings
import os
from datetime import timedelta
import logging 
logging.disable(logging.CRITICAL)

TEST = True
# Override settings for test environment
DEBUG = False  # Tests should run with DEBUG=False to catch production-like behavior

# Use a simpler password hasher for faster tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Disable email sending during tests
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Use a static secret key for tests
SECRET_KEY = 'test-secret-key-1234567890'

# Disable SSL redirects and secure cookies for tests
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# Speed up tests by reducing password hashing complexity
AUTH_PASSWORD_VALIDATORS = []

# Disable CORS restrictions for tests
CORS_ALLOW_ALL_ORIGINS = True

# Override storage to use local memory for tests
DEFAULT_FILE_STORAGE = 'django.core.files.storage.InMemoryStorage'

# Disable external services during tests
MAILGUN_API_KEY = 'test-mailgun-key'
MAILGUN_DOMAIN = 'test.example.com'

# Disable async tasks during tests
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# # Test-specific JWT settings
# SIMPLE_JWT = {
#     'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),
#     'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
#     'ROTATE_REFRESH_TOKENS': False,
#     'BLACKLIST_AFTER_ROTATION': False,
#     'ALGORITHM': 'HS256',
#     'SIGNING_KEY': SECRET_KEY,
#     'VERIFYING_KEY': None,
#     'AUTH_HEADER_TYPES': ('Bearer',),
#     'USER_ID_FIELD': 'id',
#     'USER_ID_CLAIM': 'user_id',
#     'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
#     'TOKEN_TYPE_CLAIM': 'token_type',
# }

# Disable logging during tests
LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
    'handlers': {
        'null': {
            'class': 'logging.NullHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['null'],
            'level': 'CRITICAL',
            'propagate': False,
        },
    }
}