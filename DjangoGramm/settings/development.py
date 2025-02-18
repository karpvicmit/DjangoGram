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

INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
INTERNAL_IPS = ['127.0.0.1']

SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = '796594364104-mlkvkl8eulrqaq9vh84eabn675a5g8j8.apps.googleusercontent.com'
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = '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'
