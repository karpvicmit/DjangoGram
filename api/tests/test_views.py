import pytest
import io
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken
from core.models import User, Profile, Post, PostImage, Comment, PostTag, CommentTag, PostLike, CommentLike, Follow, \
    Chat, Message

def generate_image_file(name="test.jpg", format="JPEG"):
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))
    img_io = io.BytesIO()
    img.save(img_io, format=format)
    img_io.seek(0)
    return SimpleUploadedFile(name, img_io.read(), content_type=f"image/{format.lower()}")

@pytest.mark.django_db
class TestSignupView:
    """Tests for SignupView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def url(self):
        return reverse('api:signup')

    def test_signup_success(self, client, url):
        # Define the data to be posted to the signup view
        data = {
            'username': 'test_user',
            'email': 'test_user@example.com',
            'password': 'password123',
            'first_name': 'John',
            'last_name': 'Doe',
        }

        # Make a POST request to the signup view
        response = client.post(url, data, format='json')

        # Check that the response status is 201 Created
        assert response.status_code == status.HTTP_201_CREATED

        # Check that the response contains the expected keys
        assert 'user' in response.data
        assert 'refresh' in response.data
        assert 'access' in response.data

        # Check that the user is created in the database
        user = User.objects.get(username='test_user')
        assert user is not None
        assert user.email == 'test_user@example.com'

    def test_signup_missing_field(self, client, url):
        # Missing required 'username' field
        data = {
            'email': 'test_user@example.com',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'username' in response.data

    def test_signup_invalid_email(self, client, url):
        # Invalid email format
        data = {
            'username': 'test_user',
            'email': 'invalid_email',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'email' in response.data

    def test_signup_duplicate_username(self, client, url):
        # First, create an existing user
        User.objects.create_user(
            username='existing_user',
            email='existing_user@example.com',
            password='password123'
        )

        # Try to signup with the same username
        data = {
            'username': 'existing_user',
            'email': 'new_user@example.com',
            'password': 'password123',
            'first_name': 'New',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'username' in response.data

    def test_signup_missing_password(self, client, url):
        # Missing 'password' field
        data = {
            'username': 'test_user',
            'email': 'test_user@example.com',
            'first_name': 'Test',
            'last_name': 'User'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password' in response.data

@pytest.mark.django_db
class TestLoginView:
    """Tests for LoginView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def url(self):
        return reverse('api:login')

    def test_login_success(self, client, url):
        # Create a user for testing
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='password123'
        )

        data = {
            'username': 'testuser',
            'password': 'password123'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'refresh' in response.data
        assert 'access' in response.data

    def test_login_invalid_credentials(self, client, url):
        # Create a user for testing
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='password123'
        )

        # Define incorrect login data
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'non_field_errors' in response.data

    def test_login_missing_field(self, client, url):
        # Define login data with missing password
        data = {
            'username': 'testuser',
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password' in response.data

    def test_login_non_existent_user(self, client, url):
        # Define login data for a non-existent user
        data = {
            'username': 'nonexistentuser',
            'password': 'password123'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'non_field_errors' in response.data

    def test_login_missing_username(self, client, url):
        # Define login data with missing username
        data = {
            'password': 'password123'
        }

        response = client.post(url, data, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'username' in response.data

@pytest.mark.django_db
class TestLogoutView:
    """Tests for LogoutView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def url(self):
        return reverse('api:logout')

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser',
                                        email='testuser@example.com',
                                        password='password123')

    @pytest.fixture
    def access_token(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    @pytest.fixture
    def refresh_token(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh)

    def test_logout_success(self, client, url, access_token, refresh_token):
        # Add the authorization header with the access token
        client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

        # Define the data to be posted to logout
        data = {
            'refresh': refresh_token
        }

        response = client.post(url, data, format='json')

        # Check that the response status is 205 Reset Content (successful logout)
        assert response.status_code == status.HTTP_205_RESET_CONTENT
        assert response.data['detail'] == 'You have successfully logged out.'

    def test_logout_invalid_token(self, client, url, access_token):
        # Add the authorization header with the access token
        client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

        # Define invalid refresh token data (not matching any valid token)
        invalid_refresh_token = "invalidrefresh12345"

        # Make a POST request to the logout view with an invalid refresh token
        response = client.post(url, {'refresh': invalid_refresh_token}, format='json')

        # Check that the response status is 400 Bad Request (invalid token)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['error'] == 'Invalid token.'

    def test_logout_missing_refresh_token(self, client, url, access_token):
        # Add the authorization header with the access token
        client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

        # Make a POST request to the logout view without providing the refresh token
        response = client.post(url, {}, format='json')

        # Check that the response status is 400 Bad Request (missing refresh token)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {"error": "Invalid token."}

    def test_logout_unauthorized_user(self, client, url):
        data = {"refresh": "some_invalid_token"}

        # Sending a POST request without authentication
        response = client.post(url, data, format='json')

        # Assert that the response status code is 401 Unauthorized
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data == {"detail": "Authentication credentials were not provided."}

@pytest.mark.django_db
class TestProfileView:
    """Tests for ProfileView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser",
                                        password="password123",
                                        first_name="John",
                                        last_name="Doe")

    @pytest.fixture
    def url(self, user):
        return reverse('api:profile', kwargs={'user_id': user.id})

    @pytest.fixture
    def profile(self, user):
        return Profile.objects.create(user=user, full_name=user.get_full_name())

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}


    def test_get_profile(self, client, user, profile, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["user"] == user.id
        assert response.data["full_name"] == "John Doe"

    def test_create_profile(self, client, user, url, headers):
        data = {
            "full_name": "John Doe",
            "bio": "Something what I need to say",
        }
        response = client.post(url, data, format="json", **headers)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["message"] == "Profile created successfully."
        assert Profile.objects.filter(user=user).exists()


    def test_update_profile(self, client, url, profile, headers):
        data = {
            "bio": "Updated test bio",
        }
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Profile updated successfully."
        profile.refresh_from_db()
        assert profile.bio == "Updated test bio"

    def test_delete_profile(self, client, url, profile, headers):
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Profile.objects.filter(user=profile.user).exists()

@pytest.mark.django_db
class TestPostListView:
    """Tests for PostListView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()


    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="password123")

    @pytest.fixture
    def url(self, user):
        return reverse('api:posts-list', kwargs={'user_id': user.id})

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content="Test Content")

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_user_posts(self, client, url, headers, user, post):
        response = client.get(url, **headers)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["content"] == "Test Content"

    def test_create_post(self, client, url, headers, user):
        data = {"content": "New Content"}
        response = client.post(url, data, format="json", **headers)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["message"] == "Post created successfully."
        assert Post.objects.filter(user=user, content="New Content").exists()

    def test_create_post_with_images(self, client, url, headers, user, mocker):
        mock_file = mocker.MagicMock()
        mock_file.name = "test_image.jpg"

        data = {"content": "Post with images", "images": [mock_file]}

        response = client.post(url, data, format="multipart", **headers)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["message"] == "Post created successfully."
        post = Post.objects.get(content="Post with images")
        assert PostImage.objects.filter(post=post).exists()

@pytest.mark.django_db
class TestPostDetailView:
    """Tests for PostDetailView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="password123")

    @pytest.fixture
    def url(self, post):
        return reverse('api:posts-detail', kwargs={'post_id': post.id})

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content="Test Content")

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_post_detail(self, client, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK

    def test_update_post(self, client, url, headers):
        data = {"content": "Updated content"}
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_200_OK

    def test_delete_post(self, client, url, headers):
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT

@pytest.mark.django_db
class TestCommentListView:
    """Tests for CommentListView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="testpass")

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content="Test post")

    @pytest.fixture
    def url(self, post):
        return reverse("api:comments-list", kwargs={"post_id": post.id})

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_comments(self, client, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK

    def test_create_comment_success(self, client, user, url, headers):
        client.force_authenticate(user=user)
        data = {"content": "Test comment", "user": user.id}
        response = client.post(url, data, format="json", **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["message"] == "Comment added successfully."

    def test_create_comment_unauthorized(self, client, user, url):
        data = {"content": "Test comment", "user": user.id}
        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_comment_invalid_data(self, client, user, url, headers):
        client.force_authenticate(user=user)
        data = {"content": ""}  # Empty content should fail
        response = client.post(url, data, format="json", **headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.django_db
class TestCommentDetailView:
    """Tests for CommentListView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="testpass")

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content="Test post")

    @pytest.fixture
    def comment(self, user, post):
        return Comment.objects.create(user=user, post=post, content='Test Comment')

    @pytest.fixture
    def url(self, comment):
        return reverse("api:comments-detail", kwargs={"comment_id": comment.id})

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_comment(self, url, client, comment, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == comment.id
        assert response.data['content'] == comment.content

    def test_update_comment(self, url, client, comment, headers):
        data = {'content': 'Updated Comment Content'}
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_200_OK
        comment.refresh_from_db()
        assert comment.content == 'Updated Comment Content'

    def test_delete_comment(self, url, client, comment, headers):
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Comment.objects.filter(id=comment.id).count() == 0

    def test_get_non_existing_comment(self, client, headers):
        url = reverse('api:comments-detail', args=[999])
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_404_NOT_FOUND

@pytest.mark.django_db
class TestPostTagListView:
    """Tests for PostTagListView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def url(self, post):
        return reverse("api:post-tags-list", kwargs={"post_id": post.id})

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_tags(self, client, post, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)

    def test_add_tag(self, client, post, url, headers):
        data = {'name': 'New Tag'}
        response = client.post(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['message'] == "Tag added successfully."


@pytest.mark.django_db
class TestPostTagDetailView:
    """Tests for PostTagDetailView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def tag(self, post):
        return PostTag.objects.create(post=post, name='Test Tag')

    @pytest.fixture
    def url(self, tag):
        return reverse("api:post-tags-detail", args=[tag.id])

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_update_tag(self, client, tag, url, headers):
        data = {'name': 'Updated Tag'}
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_200_OK
        tag.refresh_from_db()
        assert tag.name == 'Updated Tag'

    def test_delete_tag(self, client, tag, url, headers):
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert PostTag.objects.filter(id=tag.id).count() == 0

    def test_get_non_existing_tag(self, client, headers):
        url = reverse('api:post-tags-detail', args=[999])
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_404_NOT_FOUND

@pytest.mark.django_db
class TestCommentTagListView:
    """Tests for CommentTagListView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def comment(self, user, post):
        return Comment.objects.create(user=user, post=post, content='Test Comment')

    @pytest.fixture
    def tag(self, comment):
        return CommentTag.objects.create(comment=comment, name='Test Tag')

    @pytest.fixture
    def url(self, comment):
        return reverse("api:comment-tags-list", args=[comment.id])

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_tags(self, client, comment, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)

    def test_add_tag(self, client, comment, url, headers):
        data = {'name': 'New Tag'}
        response = client.post(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['message'] == "Tag added successfully."


@pytest.mark.django_db
class TestCommentTagDetailView:
    """Tests for CommentTagDetailView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def comment(self, user, post):
        return Comment.objects.create(user=user, post=post, content='Test Comment')

    @pytest.fixture
    def tag(self, comment):
        return CommentTag.objects.create(comment=comment, name='Test Tag')

    @pytest.fixture
    def url(self, tag):
        return reverse("api:comment-tags-detail", args=[tag.id])

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_tag(self, client, tag, url, headers):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == tag.name

    def test_get_non_existing_tag(self, client, headers):
        url = reverse('api:comment-tags-detail', args=[999])
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestPostLikeView:
    """Tests for PostLikeView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def like(self, user, post):
        return PostLike.objects.create(user=user, post=post)

    @pytest.fixture
    def url(self, post):
        return reverse("api:post-like", args=[post.id])

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}
    

    def test_get_likes(self, client, user, url, headers, like):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["user"] == user.id

    def test_add_like_authenticated(self, client, user, post, url, headers):
        client.force_authenticate(user=user)
        response = client.post(url, **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert PostLike.objects.filter(user=user, post=post).count() == 1

    def test_add_like_unauthenticated(self, client, url):
        response = client.post(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_delete_like_authenticated(self, client, user, post, url, like, headers):
        client.force_authenticate(user=user)
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not PostLike.objects.filter(user=user, post=post).exists()

    def test_delete_like_unauthenticated(self, client, url):
        response = client.delete(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_add_duplicate_like(self, client, url, headers, like):
        response = client.post(url, **headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"] == "Like already exists."


@pytest.mark.django_db
class TestCommentLikeView:
    """Tests for CommentLikeView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='testpassword')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content='Test Post Content')

    @pytest.fixture
    def comment(self, user, post):
        return Comment.objects.create(user=user, post=post, content='Test Comment Content')

    @pytest.fixture
    def like(self, user, comment):
        return CommentLike.objects.create(user=user, comment=comment)

    @pytest.fixture
    def url(self, comment):
        return reverse("api:comment-like", args=[comment.id])

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return {'HTTP_AUTHORIZATION': f'Bearer {access_token}'}

    def test_get_likes(self, client, user, url, headers, like):
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["user"] == user.id

    def test_add_like_authenticated(self, client, user, comment, url, headers):
        client.force_authenticate(user=user)
        response = client.post(url, **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert CommentLike.objects.filter(user=user, comment=comment).count() == 1

    def test_add_like_unauthenticated(self, client, url):
        response = client.post(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_delete_like_authenticated(self, client, user, post, url, like, headers):
        client.force_authenticate(user=user)
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not PostLike.objects.filter(user=user, post=post).exists()

    def test_delete_like_unauthenticated(self, client, url):
        response = client.delete(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_add_duplicate_like(self, client, url, headers, like):
        response = client.post(url, **headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"] == "Like already exists."

@pytest.mark.django_db
class TestFollowView:
    """Tests for FollowView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user1(self):
        return User.objects.create_user(username="user1", password="pass1")

    @pytest.fixture
    def user2(self):
        return User.objects.create_user(username="user2", password="pass2")

    @pytest.fixture
    def user3(self):
        return User.objects.create_user(username="user3", password="pass3")

    @pytest.fixture
    def follow1(self, user1, user2):
        return Follow.objects.create(user_follower=user1, user_following=user2)

    @pytest.fixture
    def follow2(self, user1, user3):
        return Follow.objects.create(user_follower=user1, user_following=user3)

    @pytest.fixture
    def follow3(self, user2, user1):
        return Follow.objects.create(user_follower=user2, user_following=user1)

    @pytest.fixture
    def follow_url(self, user2):
        return reverse('api:follow', args=[user2.id])

    @pytest.fixture
    def followings_url(self):
        return reverse('api:followings')

    @pytest.fixture
    def followers_url(self):
        return reverse('api:followers')

    @pytest.fixture
    def headers(self, user1):
        refresh = RefreshToken.for_user(user1)
        return {'HTTP_AUTHORIZATION': f'Bearer {str(refresh.access_token)}'}

    def test_follow_success(self, client, user1, user2, headers, follow_url):
        response = client.post(follow_url, **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert Follow.objects.filter(user_follower=user1, user_following=user2).exists()
        assert response.data["message"] == "Follow added successfully."
    
    def test_follow_duplicate(self, client, user1, user2, headers, follow_url, follow1):
        response = client.post(follow_url, **headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"] == "Follow already exists."
    
    
    def test_unfollow_success(self, client, user1, user2, headers, follow_url, follow1):
        response = client.delete(follow_url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Follow.objects.filter(user_follower=user1, user_following=user2).exists()
    
    
    def test_unfollow_nonexistent(self, client, user1, user2, headers, follow_url):
        response = client.delete(follow_url, **headers)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_followings(self, client, headers, followings_url, follow1, follow2):
        response = client.get(followings_url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        user_ids = {entry["user_following"] for entry in response.data}
        assert user_ids == {follow1.user_following.username, follow2.user_following.username}

    def test_get_followers(self, client, headers, followers_url, follow3):
        response = client.get(followers_url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["user_follower"] == follow3.user_follower.username

    def test_get_followings_empty(self, client, headers, followings_url):
        response = client.get(followings_url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_get_followers_empty(self, client, headers, followers_url):
        response = client.get(followers_url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

@pytest.mark.django_db
class TestChatListCreateView:
    """Tests for ChatListCreateView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="user", password="password123")

    @pytest.fixture
    def user2(self):
        return User.objects.create_user(username="user2", password="password456")

    @pytest.fixture
    def url(self):
        return reverse("api:chat-list-create")

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {'HTTP_AUTHORIZATION': f'Bearer {str(refresh.access_token)}'}

    def test_create_chat(self, client, user2, url, headers):
        data = {
            'members': [user2.id],
            'name': 'Test Chat',
            'type': Chat.Type.PERSONAL
        }
        response = client.post(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['message'] == 'Chat created successfully.'

    def test_get_chats(self, client, user, url, headers):
        chat1 = Chat.objects.create(name='Chat 1', type=Chat.Type.PERSONAL)
        chat2 = Chat.objects.create(name='Chat 2', type=Chat.Type.GROUP)
        chat1.members.add(user)
        chat2.members.add(user)
        response = client.get(url, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_create_chat_invalid(self, client, user, url, headers):
        data = {'type': 0} # Invalid data (chat's type is out of range)
        response = client.post(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.django_db
class TestChatUpdateDeleteView:
    """Tests for ChatUpdateDeleteView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="user", password="password123")

    @pytest.fixture
    def chat(self, user):
        return Chat.objects.create(name='Test Chat', type=Chat.Type.GROUP)

    @pytest.fixture
    def url(self, chat):
        return reverse("api:chat-update-delete", args=[chat.id])

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {'HTTP_AUTHORIZATION': f'Bearer {str(refresh.access_token)}'}

    def test_update_chat(self, client, chat, url, headers):
        data = {'name': 'Updated Chat Name'}
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['message'] == 'Chat updated successfully.'
        chat.refresh_from_db()
        assert chat.name == 'Updated Chat Name'

    def test_delete_chat(self, client, chat, url, headers):
        response = client.delete(url, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert response.data['message'] == 'Chat deleted successfully.'
        assert not Chat.objects.filter(id=chat.id).exists()

    def test_update_chat_invalid(self, client, chat, url, headers):
        data = {'type': 0} # Invalid data (chat's type is out of range)
        response = client.put(url, data, format='json', **headers)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestMessageViews:
    """Tests for MessageListCreateView, MessageUpdateDeleteView API endpoints."""

    @pytest.fixture
    def client(self):
        return APIClient()

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="user", password="pass")

    @pytest.fixture
    def user2(self):
        return User.objects.create_user(username="user2", password="pass2")

    @pytest.fixture
    def chat(self, user):
        return Chat.objects.create(name='Test Chat', type=Chat.Type.GROUP)

    @pytest.fixture
    def url_list_create(self, chat):
        return reverse('api:message-list-create', args=[chat.id])

    @pytest.fixture
    def url_update_delete(self, message):
        return reverse('api:message-update-delete', args=[message.id])

    @pytest.fixture
    def message(self, user, chat):
        message = Message.objects.create(chat=chat, sender=user, content="Test message")
        return message

    @pytest.fixture
    def headers(self, user):
        refresh = RefreshToken.for_user(user)
        return {'HTTP_AUTHORIZATION': f'Bearer {str(refresh.access_token)}'}

    def test_get_messages(self, client, chat, message, url_list_create, headers):
        response = client.get(url_list_create, **headers)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_post_message(self, client, chat, user2, url_list_create, headers):
        data = {
            "recipients": [user2.id],
            "content": "New message"
        }
        response = client.post(url_list_create, data, format="json", **headers)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['message'] == 'Message sent successfully.'

    def test_update_message(self, client, message, url_update_delete, headers):
        data = {"content": "Updated message"}
        response = client.put(url_update_delete, data, format="json", **headers)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['message'] == 'Message updated successfully.'
        message.refresh_from_db()
        assert message.content == "Updated message"

    def test_delete_message(self, client, message, url_update_delete, headers):
        response = client.delete(url_update_delete, **headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert response.data['message'] == 'Message deleted successfully.'
        assert not Message.objects.filter(id=message.id).exists()