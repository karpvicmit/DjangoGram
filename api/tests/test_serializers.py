import pytest
from rest_framework.exceptions import ValidationError
from api.serializers import UserSerializer, LoginSerializer, PostImageSerializer
from core.models import User, Profile, PostImage, Post
import io
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

def generate_image_file(name="test.jpg", format="JPEG"):
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))
    img_io = io.BytesIO()
    img.save(img_io, format=format)
    img_io.seek(0)
    return SimpleUploadedFile(name, img_io.read(), content_type=f"image/{format.lower()}")


@pytest.mark.django_db
class TestUserSerializer:
    """Tests for the UserSerializer."""

    def test_user_serializer_serialization(self):
        """Ensure User object is correctly serialized."""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass',
            'first_name': 'John',
            'last_name': 'Doe',
            'is_confirmed': True,
        }
        user = User.objects.create_user(**data)
        serializer = UserSerializer(user)

        expected_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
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


@pytest.mark.django_db
class TestPostImageSerializer:
    """Tests for the PostImageSerializer."""

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def post_image(self, post):
        return PostImage.objects.create(image_url=generate_image_file(), post=post)

    @pytest.fixture
    def serializer_data(self, post):
        return {'image_url': generate_image_file(), 'post_id': post.id}

    def test_serializer_valid(self, serializer_data):
        serializer = PostImageSerializer(data=serializer_data)
        assert serializer.is_valid()

    def test_serializer_invalid(self):
        invalid_data = {'image_url': ''}
        serializer = PostImageSerializer(data=invalid_data)
        assert not serializer.is_valid()
        assert 'image_url' in serializer.errors
