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

SOCIAL_AUTH_GOOGLE_OAUTH2_KEY = '796594364104-mlkvkl8eulrqaq9vh84eabn675a5g8j8.apps.googleusercontent.com'
SOCIAL_AUTH_GOOGLE_OAUTH2_SECRET = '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'
SOCIAL_AUTH_GOOGLE_OAUTH2_REDIRECT_URI = "https://ace9-2a02-3035-6e0-7199-6049-cb23-9bea-f273.ngrok-free.app/complete/google/"

SOCIAL_AUTH_GITHUB_KEY = 'Ov23lirXaxSvX0pSAh0V'
SOCIAL_AUTH_GITHUB_SECRET = '0c625a4fab2afa2ff3ecf524bd9f15a721cca0df'
SOCIAL_AUTH_GITHUB_REDIRECT_URL = 'http://127.0.0.1:8000/oauth/complete/github/'
SOCIAL_AUTH_GITHUB_SCOPE = ['user:email']
SOCIAL_AUTH_REDIRECT_IS_HTTPS = False
