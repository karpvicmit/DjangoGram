import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from core.models import Profile, User, PostImage, Post, PostTag, Comment, PostLike, CommentLike, Follow, Chat, Message
from django.urls import reverse
from web.forms import PostForm, PostImageForm, PostTagForm, PostImageFormSet, PostTagFormSet
from django.core.files.storage import default_storage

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
    """
    Tests for ProfileView, EditProfileView, DeleteProfileView, UserProfileView
    """

    @pytest.fixture
    def user(self):
        """Create a test user."""
        return User.objects.create_user(username="testuser", password="password123")

    @pytest.fixture
    def users(self):
        """Create two users, one following another."""
        user1 = User.objects.create_user(username="testuser1", password="password123")
        user2 = User.objects.create_user(username="testuser2", password="password123")
        return user1, user2

    def test_get_profile_view(self, client, user):
        """Check if the profile page is accessible."""
        client.force_login(user)
        response = client.get(reverse("profile"))
        assert response.status_code == 200
        assert "profile/profile.html" in [t.name for t in response.templates]
        assert response.context["user"] == user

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
        post_contents = response.content.decode()
        assert response.status_code == 200
        assert "feed.html" in [t.name for t in response.templates]
        assert post1.content in post_contents
        assert post2.content in post_contents  # user1 follows user2

    def test_feed_shows_likes_count(self, client, users, posts):
        """Ensure that posts display the correct number of likes."""
        user1, _ = users
        post1, _ = posts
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
        PostLike.objects.create(user=user1, post=post1)
        client.force_login(user1)
        response = client.get(reverse("feed"))
        assert response.status_code == 200
        assert "feed.html" in [t.name for t in response.templates]
        assert 'checked' in response.content.decode()

@pytest.mark.django_db
class TestPostView:
    """
    Tests for CreatePostView, CreatePostImageForm, CreatePostTagForm, PostDetailView, EditPostView, DeletePostView
    """

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='password')

    @pytest.fixture
    def client_logged_in(self, client, user):
        client.force_login(user)
        return client

    @pytest.fixture
    def create_post_url(self):
        return reverse('create_post')

    @pytest.fixture
    def feed_url(self):
        return reverse('feed')

    @pytest.fixture
    def test_post(self, user):
        return Post.objects.create(user=user, content="Test post content")

    def test_get_request_creates_empty_forms(self, client_logged_in, create_post_url):
        response = client_logged_in.get(create_post_url)
        assert response.status_code == 200
        assert isinstance(response.context['post_form'], PostForm)
        assert isinstance(response.context['post_image_formset'], PostImageFormSet)
        assert isinstance(response.context['post_tag_formset'], PostTagFormSet)

    def test_post_request_creates_new_post(self, client_logged_in, create_post_url, feed_url, user):
        data = {
            'content': 'Test post content',
            'post_image-TOTAL_FORMS': '1',
            'post_image-INITIAL_FORMS': '0',
            'post_image-0-image_url': '',
            'post_tag-TOTAL_FORMS': '1',
            'post_tag-INITIAL_FORMS': '0',
            'post_tag-0-name': 'testtag',
        }
        response = client_logged_in.post(create_post_url, data)
        post = Post.objects.first()
        assert Post.objects.count() == 1
        assert post.content == 'Test post content'
        assert post.user == user
        assert PostTag.objects.count() == 1
        assert PostTag.objects.first().name == 'testtag'
        assert response.status_code == 302
        assert response.url == feed_url

    def test_post_request_with_invalid_form(self, client_logged_in, create_post_url):
        data = {
            'content': '',  # Некорректный контент
            'post_image-TOTAL_FORMS': '1',
            'post_image-INITIAL_FORMS': '0',
            'post_image-0-image_url': '',
            'post_tag-TOTAL_FORMS': '1',
            'post_tag-INITIAL_FORMS': '0',
            'post_tag-0-name': '',
        }
        response = client_logged_in.post(create_post_url, data)
        assert Post.objects.count() == 0
        assert 'content' in response.context['post_form'].errors
        assert response.context['post_form'].errors['content'] == ['This field is required.']

    def test_post_request_creates_post_without_images_and_tags(self, client_logged_in, create_post_url, feed_url):
        data = {
            'content': 'Test post without images or tags',
            'post_image-TOTAL_FORMS': '0',
            'post_image-INITIAL_FORMS': '0',
            'post_tag-TOTAL_FORMS': '0',
            'post_tag-INITIAL_FORMS': '0',
        }
        response = client_logged_in.post(create_post_url, data)
        post = Post.objects.first()
        assert Post.objects.count() == 1
        assert post.content == 'Test post without images or tags'
        assert PostImage.objects.count() == 0
        assert PostTag.objects.count() == 0
        assert response.status_code == 302
        assert response.url == feed_url

    def test_get_request_returns_post_image_form(self, client):
        url = reverse('create_post_image_form')
        response = client.get(url)
        assert response.status_code == 200
        assert 'post/post_image_form.html' in [t.name for t in response.templates]
        assert isinstance(response.context['post_image_form'], PostImageForm)

    def test_get_request_returns_post_tag_form(self, client):
        url = reverse('create_post_tag_form')
        response = client.get(url)
        assert response.status_code == 200
        assert 'post/post_tag_form.html' in [t.name for t in response.templates]
        assert isinstance(response.context['post_tag_form'], PostTagForm)

    def test_post_detail_view(self, client, user, test_post):
        PostImage.objects.create(post=test_post, image_url="image1.jpg")
        PostTag.objects.create(post=test_post, name="TestTag")
        url = reverse('post_detail', kwargs={'post_id': test_post.id})
        response = client.get(url)
        assert response.status_code == 200
        assert test_post.content in response.content.decode()
        assert "image1.jpg" in response.content.decode()
        assert "TestTag" in response.content.decode()
        assert 'post/post_detail.html' in [t.name for t in response.templates]

    def test_edit_post_get(self, client, user, test_post):
        PostImage.objects.create(post=test_post, image_url="image1.jpg")
        PostTag.objects.create(post=test_post, name="TestTag")
        url = reverse('edit_post', kwargs={'post_id': test_post.id})
        response = client.get(url)
        assert response.status_code == 200
        assert 'post/edit_post.html' in [t.name for t in response.templates]
        assert 'post_form' in response.context
        assert 'post_image_formset' in response.context
        assert 'post_tag_formset' in response.context

    def test_edit_post_post_valid(self, client, user, test_post):
        post_image = PostImage.objects.create(post=test_post, image_url="image1.jpg")
        post_tag = PostTag.objects.create(post=test_post, name="TestTag")
        url = reverse('edit_post', kwargs={'post_id': test_post.id})
        post_data = {
            'content': "Updated post content",
        }
        post_image_data = {
            'post_image-TOTAL_FORMS': '1',
            'post_image-INITIAL_FORMS': '1',
            'post_image-0-id': post_image.id,
        }
        post_tag_data = {
            'post_tag-TOTAL_FORMS': '1',
            'post_tag-INITIAL_FORMS': '1',
            'post_tag-0-id': post_tag.id,
            'post_tag-0-name': 'UpdatedTag'
        }
        response = client.post(url, data={**post_data, **post_image_data, **post_tag_data})
        assert response.status_code == 302
        assert response.url == reverse('post_detail', kwargs={'post_id': test_post.id})
        test_post.refresh_from_db()
        assert test_post.content == "Updated post content"

    def test_delete_post_get(self, client, user, test_post):
        url = reverse('delete_post', kwargs={'post_id': test_post.id})
        response = client.get(url)
        assert response.status_code == 200
        assert 'post/delete_post.html' in [template.name for template in response.templates]

    def test_delete_post_post(self, client, user, test_post):
        url = reverse('delete_post', kwargs={'post_id': test_post.id})
        response = client.post(url)
        assert response.status_code == 302
        assert response.url == reverse('feed')
        assert not Post.objects.filter(id=test_post.id).exists()

    def test_delete_post_image_deleted(self, client, user, test_post, mocker):
        image = SimpleUploadedFile(
            name="test_image.jpg",
            content=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x10',
            content_type="image/jpeg"
        )
        post_image = PostImage.objects.create(post=test_post, image_url=image)
        mock_delete = mocker.patch.object(default_storage, 'delete')
        url = reverse('delete_post', kwargs={'post_id': test_post.id})
        response = client.post(url)
        assert response.status_code == 302
        assert not Post.objects.filter(id=test_post.id).exists()
        assert not PostImage.objects.filter(id=post_image.id).exists()
        mock_delete.assert_called_once_with(post_image.image_url.path)

@pytest.mark.django_db
class TestCommentView:
    """
    Tests for CommentFeedView, CreateCommentView, EditCommentView, DeleteCommentView
    """

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username='testuser', password='password')

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content="Test post content")

    def test_comment_feed_view(self, client, user, post):
        comment = Comment.objects.create(post=post, user=user, content="First comment")
        Comment.objects.create(post=post, user=user, content="Second comment")
        CommentLike.objects.create(user=user, comment=comment)
        url = reverse('comments', kwargs={'post_id': post.id})
        client.force_login(user)
        response = client.get(url)
        comments = response.context['comments']
        assert response.status_code == 200
        assert 'comments' in response.context
        assert len(comments) == 2
        assert comments[0].content == "Second comment"
        assert comments[1].content == "First comment"
        assert comments[1].likes_count == 1
        assert comments[0].likes_count == 0
        assert comments[1].user_like is True
        assert comments[0].user_like is False

    def test_create_comment_get(self, client, user, post):
        url = reverse('create_comment', kwargs={'post_id': post.id})
        client.force_login(user)
        response = client.get(url)
        assert response.status_code == 200
        assert 'comment_form' in response.context
        assert response.context['post_id'] == post.id

    def test_create_comment_post(self, client, user, post):
        url = reverse('create_comment', kwargs={'post_id': post.id})
        client.force_login(user)
        response = client.post(url, data={'content': 'New comment'})
        assert response.status_code == 200
        assert Comment.objects.filter(post=post, user=user, content='New comment').exists()

    def test_edit_comment_get(self, client, user, post):
        comment = Comment.objects.create(post=post, user=user, content="Original comment")
        url = reverse('edit_comment', kwargs={'post_id': post.id, 'comment_id': comment.id})
        client.force_login(user)
        response = client.get(url)
        assert response.status_code == 200
        assert 'comment_form' in response.context
        assert response.context['post_id'] == post.id

    def test_edit_comment_post(self, client, user, post):
        comment = Comment.objects.create(post=post, user=user, content="Original comment")
        url = reverse('edit_comment', kwargs={'post_id': post.id, 'comment_id': comment.id})
        client.force_login(user)
        response = client.post(url, data={'content': 'Updated comment'})
        assert response.status_code == 200
        comment.refresh_from_db()
        assert comment.content == "Updated comment"

    def test_delete_comment_get(self, client, user, post):
        post = Post.objects.create(user=user, content="Test post content")
        comment = Comment.objects.create(post=post, user=user, content="Comment to delete")
        url = reverse('delete_comment', kwargs={'post_id': post.id, 'comment_id': comment.id})
        client.force_login(user)
        response = client.get(url)
        assert response.status_code == 200
        assert response.context['post_id'] == post.id
        assert response.context['comment_id'] == comment.id

    def test_delete_comment_post(self, client, user, post):
        post = Post.objects.create(user=user, content="Test post content")
        comment = Comment.objects.create(post=post, user=user, content="Comment to delete")
        url = reverse('delete_comment', kwargs={'post_id': post.id, 'comment_id': comment.id})
        client.force_login(user)
        response = client.post(url)
        assert response.status_code == 302
        assert not Comment.objects.filter(id=comment.id).exists()
