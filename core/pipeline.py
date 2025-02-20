from social_core.exceptions import AuthException
from django.contrib.auth import get_user_model

User = get_user_model()


def associate_by_email(backend, details, user=None, *args, **kwargs):
    """
    Привязывает социальную учетную запись к существующему пользователю с таким же email.
    """
    print("Вызван associate_by_email")

    if user:
        print(f"Пользователь уже есть: {user}")
        return None

    email = details.get('email')
    print(f"Email из OAuth: {email}")

    if not email:
        raise AuthException(backend, "Email не найден")

    try:
        existing_user = User.objects.get(email=email)
        print(f"Найден существующий пользователь: {existing_user}")
        return {'user': existing_user}
    except User.DoesNotExist:
        print("Пользователь с таким email не найден")
        return None
