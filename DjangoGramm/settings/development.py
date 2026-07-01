from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# База даних для розробки
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
INTERNAL_IPS = ['http://localhost:8000 ', '127.0.0.1']

SOCIAL_AUTH_GOOGLE_CLIENT_ID = '796594364104-mlkvkl8eulrqaq9vh84eabn675a5g8j8.apps.googleusercontent.com '
SOCIAL_AUTH_GOOGLE_SECRET = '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'

GITHUB_CLIENT_ID = "Ov23lirXaxSvX0pSAh0V"
GITHUB_SECRET = "a69e10e6bb0c330db395a2f36d226ea3e8c4133f"
