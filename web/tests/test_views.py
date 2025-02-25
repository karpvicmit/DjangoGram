import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.messages import get_messages
from django.test import Client
from core.models import Profile, User, PostImage, Post, Comment, PostLike, CommentLike, Follow, Chat, Message

@pytest.mark.django_db
class TestSignupView:
    def test_get_signup_view(self, client):
        """Проверяем, что GET-запрос возвращает страницу регистрации"""
        response = client.get(reverse("signup"))
        assert response.status_code == 200
        assert "registration/signup.html" in [t.name for t in response.templates]

    def test_successful_signup(self, client):
        """Проверяем успешную регистрацию нового пользователя"""
        response = client.post(
            reverse("signup"),
            {
                "username": "testuser",
                "email": "test@example.com",
                "password1": "SuperSecurePass123",
                "password2": "SuperSecurePass123",
                "first_name": "Test",
                "last_name": "User"
            },
            follow=True,
        )

        assert response.status_code == 200
        assert User.objects.filter(username="testuser").exists()
        assert response.wsgi_request.user.is_authenticated
        assert response.redirect_chain[-1][0] == reverse("feed")

    def test_failed_signup(self, client):
        """Проверяем неудачную регистрацию (пароли не совпадают)"""
        response = client.post(
            reverse("signup"),
            {
                "username": "testuser",
                "email": "test@example.com",
                "password1": "SuperSecurePass123",
                "password2": "WrongPass123",
            },
        )

        print(response.content.decode())  # Посмотреть реальный HTML-ответ

        assert response.status_code == 200
        assert not User.objects.filter(username="testuser").exists()
        assert "Unsuccessful registration" in response.content.decode()


@pytest.mark.django_db
class TestLoginView:
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="SuperSecurePass123")

    def test_get_login_view(self, client):
        """Проверяем, что GET-запрос возвращает страницу логина"""
        response = client.get(reverse("login"))
        assert response.status_code == 200
        assert "registration/login.html" in [t.name for t in response.templates]

    def test_successful_login(self, client, user):
        """Проверяем успешный вход в систему"""
        response = client.post(
            reverse("login"),
            {"username": "testuser", "password": "SuperSecurePass123"},
            follow=True,
        )
        assert response.status_code == 200
        assert response.wsgi_request.user.is_authenticated
        assert response.redirect_chain[-1][0] == reverse("feed")
        messages = list(get_messages(response.wsgi_request))
        assert any("You have successfully logged in!" in str(m) for m in messages)

    def test_failed_login(self, client):
        """Проверяем неудачный вход (неверные данные)"""
        response = client.post(
            reverse("login"),
            {"username": "wronguser", "password": "wrongpassword"},
        )

        print(response.content.decode())  # Посмотреть, что реально пришло

        assert response.status_code == 200
        assert not response.wsgi_request.user.is_authenticated
        assert "Invalid username or password." in response.content.decode()


@pytest.mark.django_db
class TestLogoutView:
    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="SuperSecurePass123")

    def test_logout(self, client, user):
        """Проверяем выход пользователя из системы"""
        client.login(username="testuser", password="SuperSecurePass123")
        response = client.get(reverse("logout"), follow=True)
        assert response.status_code == 200
        assert not response.wsgi_request.user.is_authenticated
        assert response.redirect_chain[-1][0] == reverse("login")


@pytest.mark.django_db
class TestProfileView:
    """Tests for viewing and editing user profiles."""

    @pytest.fixture
    def user(self):
        """Create a test user."""
        return User.objects.create_user(username="testuser", password="password123")

    def test_get_profile_view(self, client, user):
        """Check if the profile page is accessible."""
        client.force_login(user)
        response = client.get(reverse("profile"))
        assert response.status_code == 200
        assert "profile/profile.html" in [t.name for t in response.templates]
        assert response.context["user"] == user


@pytest.mark.django_db
class TestEditProfileView:
    """Tests for editing user profiles."""

    @pytest.fixture
    def user(self):
        """Create a test user."""
        return User.objects.create_user(username="testuser", password="password123")

    def test_get_edit_profile_view(self, client, user):
        """Check if the edit profile page is accessible."""
        client.force_login(user)
        response = client.get(reverse("edit_profile"))
        assert Profile.objects.filter(user=user).exists()
        assert response.status_code == 200
        assert "profile/edit_profile.html" in [t.name for t in response.templates]
        assert "form" in response.context

    def test_successful_profile_edit(self, client, user):
        """Ensure the user can successfully edit their profile."""
        client.force_login(user)
        response = client.post(
            reverse("edit_profile"),
            {"full_name": "Updated Name", "bio": "Updated Bio"},
            follow=True,
        )
        assert response.status_code == 200
        profile = Profile.objects.get(user=user)
        assert profile.full_name == "Updated Name"
        assert profile.bio == "Updated Bio"


@pytest.mark.django_db
class TestDeleteProfileView:
    """Tests for deleting user profiles."""

    @pytest.fixture
    def user(self):
        """Create a test user."""
        return User.objects.create_user(username="testuser", password="password123")

    def test_get_delete_profile_view(self, client, user):
        """Check if the delete profile confirmation page is accessible."""
        client.force_login(user)
        response = client.get(reverse("delete_profile"))
        assert response.status_code == 200
        assert "profile/delete_profile.html" in [t.name for t in response.templates]

    def test_successful_profile_deletion(self, client, user):
        """Ensure a user can delete their profile and account."""
        client.force_login(user)
        response = client.post(reverse("delete_profile"), follow=True)
        assert response.status_code == 200
        assert not User.objects.filter(username="testuser").exists()
        assert not Profile.objects.filter(user=user).exists()

        messages = list(get_messages(response.wsgi_request))
        assert any("Your account and profile have been successfully deleted." in str(m) for m in messages)


@pytest.mark.django_db
class TestUserProfileView:
    """Tests for viewing other user profiles."""

    @pytest.fixture
    def users(self):
        """Create two users, one following another."""
        user1 = User.objects.create_user(username="testuser1", password="password123")
        user2 = User.objects.create_user(username="testuser2", password="password123")
        return user1, user2

    def test_get_other_user_profile(self, client, users):
        """Ensure a user can view another user's profile."""
        user1, user2 = users
        client.force_login(user1)
        response = client.get(reverse("user_profile", args=[user2.id]))
        assert response.status_code == 200
        assert "profile/profile.html" in [t.name for t in response.templates]
        assert response.context["user"] == user2

    def test_following_status(self, client, users):
        """Check if 'is_follower' context works correctly."""
        user1, user2 = users
        Follow.objects.create(user_follower=user1, user_following=user2)

        client.force_login(user1)
        response = client.get(reverse("user_profile", args=[user2.id]))
        assert response.status_code == 200
        assert response.context["is_follower"] is True