import pytest
from rest_framework.exceptions import ValidationError
from api.serializers import UserSerializer, LoginSerializer
from core.models import User, Profile


@pytest.mark.django_db
class TestUserSerializer:
    """Tests for the UserSerializer."""

    def test_user_serializer_serialization(self):
        """Ensure User object is correctly serialized."""
        user = User.objects.create_user(username='testuser', email='test@example.com', password='testpass', is_confirmed=True)
        serializer = UserSerializer(user)

        expected_data = {
            'id': user.id,
            'username': 'testuser',
            'email': 'test@example.com',
            'is_confirmed': True,
        }

        assert serializer.data == expected_data

    def test_user_serializer_deserialization(self):
        """Ensure valid data is deserialized and creates a new user."""
        data = {
            'username': 'new_user',
            'email': 'new@example.com',
            'password': 'securepass',
            'is_confirmed': False
        }

        serializer = UserSerializer(data=data)
        assert serializer.is_valid(), serializer.errors

        user = serializer.save()  # Create user
        assert User.objects.filter(username='new_user').exists()
        assert user.email == 'new@example.com'
        assert not user.is_confirmed

@pytest.mark.django_db
class TestLoginSerializer:
    """Tests for the LoginSerializer."""

    def test_login_serializer_valid_credentials(self):
        """Ensure valid credentials authenticate the user."""
        user = User.objects.create_user(username="testuser", password="testpass")
        data = {"username": "testuser", "password": "testpass"}

        serializer = LoginSerializer(data=data)
        assert serializer.is_valid(), serializer.errors

        authenticated_user = serializer.validated_data
        assert authenticated_user == user

    def test_login_serializer_invalid_credentials(self):
        """Ensure incorrect credentials raise a validation error."""
        data = {"username": "wronguser", "password": "wrongpass"}

        serializer = LoginSerializer(data=data)
        assert not serializer.is_valid()  # Validation should fail

        with pytest.raises(ValidationError, match="Incorrect credentials."):
            serializer.is_valid(raise_exception=True)

    def test_login_serializer_missing_fields(self):
        """Ensure missing fields cause validation failure."""
        data = {"username": "testuser"}

        serializer = LoginSerializer(data=data)
        assert not serializer.is_valid()  # Validation should fail
        assert "password" in serializer.errors  # Ensure password field is required