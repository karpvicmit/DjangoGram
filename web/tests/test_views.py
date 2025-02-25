import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.messages import get_messages
from django.test import Client
from core.models import Profile, User, PostImage, Post, Comment, PostLike, CommentLike, Follow, Chat, Message

@pytest.mark.django_db
class TestSignupView:
    """Tests for user signup functionality."""

    def test_get_signup_view(self, client):
        """Check if signup page is accessible."""
        response = client.get(reverse("signup"))
        assert response.status_code == 200
        assert "registration/signup.html" in [t.name for t in response.templates]

    def test_successful_signup(self, client):
        """Verify that a new user can successfully sign up."""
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
        """Check that invalid signup data prevents user registration."""
        response = client.post(
            reverse("signup"),
            {
                "username": "testuser",
                "email": "test@example.com",
                "password1": "SuperSecurePass123",
                "password2": "WrongPass123",
            },
        )

        assert response.status_code == 200
        assert not User.objects.filter(username="testuser").exists()
        assert "Unsuccessful registration" in response.content.decode()


@pytest.mark.django_db
class TestLoginView:
    """Tests for user login functionality."""

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="SuperSecurePass123")

    def test_get_login_view(self, client):
        """Check if login page is accessible."""
        response = client.get(reverse("login"))
        assert response.status_code == 200
        assert "registration/login.html" in [t.name for t in response.templates]

    def test_successful_login(self, client, user):
        """Verify that a user can log in successfully."""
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
        """Check that incorrect credentials prevent login."""
        response = client.post(
            reverse("login"),
            {"username": "wronguser", "password": "wrongpassword"},
        )

        assert response.status_code == 200
        assert not response.wsgi_request.user.is_authenticated
        assert "Invalid username or password." in response.content.decode()


@pytest.mark.django_db
class TestLogoutView:
    """Tests for user logout functionality."""

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="SuperSecurePass123")

    def test_logout(self, client, user):
        """Ensure a logged-in user can successfully log out."""
        client.login(username="testuser", password="SuperSecurePass123")
        response = client.get(reverse("logout"), follow=True)
        assert response.status_code == 200
        assert not response.wsgi_request.user.is_authenticated
        assert response.redirect_chain[-1][0] == reverse("login")


@pytest.mark.django_db
class TestProfileView:
    """Tests for profile-related views."""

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


@pytest.mark.django_db
class TestFeedView:
    """Tests for FeedView."""

    @pytest.fixture
    def users(self):
        """Create two users and establish a following relationship."""
        user1 = User.objects.create_user(username="user1", password="password123")
        user2 = User.objects.create_user(username="user2", password="password123")
        Follow.objects.create(user_follower=user1, user_following=user2)
        return user1, user2

    @pytest.fixture
    def posts(self, users):
        """Create posts for both users."""
        user1, user2 = users
        post1 = Post.objects.create(user=user1, content="Post by user1")
        post2 = Post.objects.create(user=user2, content="Post by user2")
        return post1, post2

    def test_feed_redirects_if_not_authenticated(self, client):
        """Ensure that an unauthenticated user is redirected to login."""
        response = client.get(reverse("feed"))

        assert response.status_code == 302
        assert response.url == reverse("login")


    def test_feed_displays_followed_and_own_posts(self, client, users, posts):
        """Check if feed shows own and followed posts."""
        user1, user2 = users
        post1, post2 = posts

        client.force_login(user1)
        response = client.get(reverse("feed"))

        assert response.status_code == 200
        assert "feed.html" in [t.name for t in response.templates]

        # Check if both posts are in the response
        post_contents = response.content.decode()
        assert post1.content in post_contents
        assert post2.content in post_contents  # user1 follows user2

    def test_feed_shows_likes_count(self, client, users, posts):
        """Ensure that posts display the correct number of likes."""
        user1, _ = users
        post1, _ = posts

        # User1 likes their own post
        PostLike.objects.create(user=user1, post=post1)

        client.force_login(user1)
        response = client.get(reverse("feed"))

        assert response.status_code == 200
        assert "feed.html" in [t.name for t in response.templates]
        assert '<span id="posts-1-like-count" class="badge text-bg-light">1</span>' in response.content.decode()

    def test_feed_shows_if_user_liked_post(self, client, users, posts):
        """Check if 'user_like' annotation correctly shows liked posts."""
        user1, _ = users
        post1, _ = posts

        # User1 likes post1
        PostLike.objects.create(user=user1, post=post1)

        client.force_login(user1)
        response = client.get(reverse("feed"))

        assert response.status_code == 200
        assert "feed.html" in [t.name for t in response.templates]
        assert 'checked' in response.content.decode()