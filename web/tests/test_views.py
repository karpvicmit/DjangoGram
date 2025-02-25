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
