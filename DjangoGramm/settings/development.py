from .base import *

DEBUG = True

ALLOWED_HOSTS = []

# База даних для розробки
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.your_email_provider.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'some_email@example.com'
EMAIL_HOST_PASSWORD = 'email_password'

SITE_URL = 'http://localhost:8000/'