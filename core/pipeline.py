from social_core.exceptions import AuthException
from django.contrib.auth import get_user_model

User = get_user_model()


def associate_by_email(backend, details, user=None, *args, **kwargs):
    """Links a social account to an existing user with the same email."""
    if user:
        return None
    email = details.get('email')
    if not email:
        raise AuthException(backend, "Email not found")
    try:
        existing_user = User.objects.get(email=email)
        return {'user': existing_user}
    except User.DoesNotExist:
        return None
