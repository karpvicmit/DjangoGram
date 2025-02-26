import pytest
from unittest.mock import Mock
from django.contrib.auth import get_user_model
from social_core.exceptions import AuthException
from core.pipeline import associate_by_email

User = get_user_model()


@pytest.mark.django_db
def test_associate_by_email_existing_user():
    """If a user with that email exists, it is returned."""
    user = User.objects.create_user(username="testuser", email="test@example.com", password="testpass")
    backend = Mock()
    details = {"email": "test@example.com"}

    result = associate_by_email(backend, details)
    assert result == {"user": user}


@pytest.mark.django_db
def test_associate_by_email_no_user():
    """If there is no user with this email, None is returned."""
    backend = Mock()
    details = {"email": "nonexistent@example.com"}

    result = associate_by_email(backend, details)
    assert result is None


def test_associate_by_email_no_email():
    """If the email is missing, an exception is thrown."""
    backend = Mock()
    details = {}

    with pytest.raises(AuthException, match="Email not found"):
        associate_by_email(backend, details)


@pytest.mark.django_db
def test_associate_by_email_user_already_authenticated():
    """If the user has already been passed, the function returns None."""
    user = User.objects.create_user(username="testuser", email="test@example.com", password="testpass")
    backend = Mock()
    details = {"email": "test@example.com"}

    result = associate_by_email(backend, details, user=user)
    assert result is None
