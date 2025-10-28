"""
Django test settings for beelistic project.
"""

from core.settings.settings import *  # Import all base settings
import os
from datetime import timedelta
import logging 
logging.disable(logging.CRITICAL)
from core.settings.test import *  # Import test-specific settings

DATABASES = {
    'default': {
        'ENGINE': 'django_tenants.postgresql_backend',
        'NAME': 'gitlab_runner',
        'USER': 'gitlab_runner',  
        'PASSWORD': 'gitlab_runner', 
        'HOST': 'postgres',  
        'PORT': '',  
        'SCHEMA': 'public',
    }
}
