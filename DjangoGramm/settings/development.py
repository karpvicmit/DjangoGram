from .base import *

DEBUG = True

ALLOWED_HOSTS = ['127.0.0.1', '1628-2a02-3035-6e0-7199-6049-cb23-9bea-f273.ngrok-free.app']

# База даних для розробки
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
INTERNAL_IPS = ['127.0.0.1', '1628-2a02-3035-6e0-7199-6049-cb23-9bea-f273.ngrok-free.app']

SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = '796594364104-mlkvkl8eulrqaq9vh84eabn675a5g8j8.apps.googleusercontent.com'
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = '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'
SOCIAL_AUTH_GOOGLE_OAUTH2_REDIRECT_URI = "https://1628-2a02-3035-6e0-7199-6049-cb23-9bea-f273.ngrok-free.app/complete/google/"

