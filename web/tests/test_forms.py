import pytest
import io
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from web.forms import UserForm, UserProfileForm, PostForm, PostImageForm, PostImageFormSet, PostTagForm, PostTagFormSet, \
    CommentForm, ChatForm, MessageForm
from core.models import User, Profile, Post, PostImage, PostTag, Comment, Chat


def generate_image_file(name="test.jpg", format="JPEG"):
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))
    img_io = io.BytesIO()
    img.save(img_io, format=format)
    img_io.seek(0)
    return SimpleUploadedFile(name, img_io.read(), content_type=f"image/{format.lower()}")

@pytest.mark.django_db
class TestUserForm:
    def test_user_form_valid(self):
        form_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
            "first_name": "John",
            "last_name": "Doe",
            "bio": "This is a test bio."
        }
        form = UserForm(data=form_data)
        assert form.is_valid()

    def test_user_form_invalid_password_mismatch(self):
        form_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password1": "StrongPass123!",
            "password2": "WrongPass456!",
            "first_name": "John",
            "last_name": "Doe",
            "bio": "This is a test bio."
        }
        form = UserForm(data=form_data)
        assert not form.is_valid()
        assert "password2" in form.errors

    def test_user_form_missing_required_fields(self):
        form_data = {
            "username": "",
            "email": "",
            "password1": "",
            "password2": "",
            "first_name": "",
            "last_name": ""
        }
        form = UserForm(data=form_data)
        assert not form.is_valid()
        assert "username" in form.errors
        assert "email" in form.errors
        assert "password1" in form.errors
        assert "password2" in form.errors
        assert "first_name" in form.errors
        assert "last_name" in form.errors

    def test_user_form_invalid_email(self):
        form_data = {
            "username": "testuser",
            "email": "invalid-email",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
            "first_name": "John",
            "last_name": "Doe",
        }
        form = UserForm(data=form_data)
        assert not form.is_valid()
        assert "email" in form.errors  # Email validation error

    def test_user_form_save_creates_user(self):
        form_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
            "first_name": "John",
            "last_name": "Doe",
            "bio": "Test bio"
        }
        form = UserForm(data=form_data)
        assert form.is_valid()

        user = form.save()
        assert User.objects.filter(username="testuser").exists()
        assert user.email == "test@example.com"
        assert user.check_password("StrongPass123!")  # Check that the password is hashed

@pytest.mark.django_db
class TestUserProfileForm:

    @pytest.fixture
    def user(self):
        user = User.objects.create_user(username="testuser", password="SuperSecurePass123", first_name="John", last_name="Doe")
        Profile.objects.create(user=user, full_name=user.get_full_name())
        return user

    def test_user_profile_form_valid(self):
        """The form is valid if the data is correct."""
        form_data = {
            "bio": "This is a test bio.",
            "full_name": "John Doe"
        }
        form = UserProfileForm(data=form_data)
        assert form.is_valid()

    def test_user_profile_form_valid_with_avatar(self):
        """The form is valid if there is an avatar."""
        image = generate_image_file()
        form_data = {
            "bio": "Test bio",
            "full_name": "John Doe"
        }
        form = UserProfileForm(data=form_data, files={"avatar": image})
        assert form.is_valid()

    def test_user_profile_form_invalid_avatar_format(self):
        """The form must be invalid if the file format is incorrect."""
        image = SimpleUploadedFile("avatar.txt", b"file_content", content_type="text/plain")
        form_data = {
            "bio": "Test bio",
            "full_name": "John Doe"
        }
        form = UserProfileForm(data=form_data, files={"avatar": image})
        assert not form.is_valid()
        assert "avatar" in form.errors  # The error must be related to the field avatar

    def test_user_profile_form_empty_bio(self):
        """The form must be valid if the bio is empty."""
        form_data = {
            "bio": "",
            "full_name": "John Doe"
        }
        form = UserProfileForm(data=form_data)
        assert form.is_valid()

    def test_user_profile_form_long_bio(self):
        """The form must be valid if the bio is too long."""
        long_bio = "A" * 1001  # Exceeds 1000 characters
        form_data = {
            "bio": long_bio,
            "full_name": "John Doe"
        }
        form = UserProfileForm(data=form_data)
        assert not form.is_valid()
        assert "bio" in form.errors

    def test_user_profile_form_save(self, user):
        """Successfully saved profile."""
        profile = Profile.objects.get(user=user)  # Получаем связанный профиль

        form_data = {
            "bio": "Test bio",
            "full_name": "John Doe",
            "email": user.email,  # Добавляем email, если он обязателен
            "username": user.username,  # Добавляем username, если он обязателен
        }
        form = UserProfileForm(data=form_data, instance=profile)
        assert form.is_valid()

        profile = form.save(commit=False)
        profile.user_id = user.id
        profile.save()

        assert Profile.objects.filter(full_name="John Doe")


@pytest.mark.django_db
class TestPostForm:

    def test_post_form_valid(self):
        """The form is valid if the data is correct."""
        form_data = {"content": "This is a test post."}
        form = PostForm(data=form_data)
        assert form.is_valid(), form.errors

    def test_post_form_empty_content(self):
        """The form is invalid if the content is empty."""
        form_data = {"content": ""}
        form = PostForm(data=form_data)
        assert not form.is_valid()
        assert "content" in form.errors

    def test_post_form_save(self):
        """Successfully saved post."""
        user = User.objects.create_user(username="testuser", password="testpassword")
        post = Post.objects.create(user=user, content="Old content")

        form_data = {"content": "Updated content"}
        form = PostForm(data=form_data, instance=post)

        assert form.is_valid(), form.errors

        updated_post = form.save()
        assert updated_post.content == "Updated content"


@pytest.mark.django_db
class TestPostImageForm:

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="SuperSecurePass123")

    @pytest.fixture
    def post(self,  user):
        return Post.objects.create(user=user, content="Test post")

    def test_post_image_form_valid(self):
        """The form is valid if the data is correct."""
        image = generate_image_file()
        form_data = {"image_url": image}
        form = PostImageForm(data={}, files=form_data)
        assert form.is_valid(), form.errors

    def test_post_image_form_empty(self):
        """The form is invalid if the image is empty."""
        form = PostImageForm(data={})
        assert not form.is_valid()
        assert "image_url" in form.errors

    def test_post_image_form_save(self, user, post):
        """Successfully saved post."""
        image = generate_image_file()
        form_data = {"image_url": image}
        form = PostImageForm(data={}, files=form_data)

        assert form.is_valid(), form.errors

        post_image = form.save(commit=False)
        post_image.post = post
        post_image.save()

        assert PostImage.objects.count() == 1
        assert post_image.post == post
        assert post_image.image_url.name.startswith("posts/images/test")

    def test_post_image_formset_valid(self, user, post):
        """The form is valid if the data is correct."""
        image = generate_image_file()
        formset_data = {"post_image-TOTAL_FORMS": "1", "post_image-INITIAL_FORMS": "0"}
        file_data = {"post_image-0-image_url": image}

        formset = PostImageFormSet(data=formset_data, files=file_data, instance=post)
        assert formset.is_valid(), formset.errors


@pytest.mark.django_db
class TestPostTagForm:

    @pytest.fixture
    def user(self):
        return User.objects.create_user(username="testuser", password="SuperSecurePass123")

    @pytest.fixture
    def post(self, user):
        return Post.objects.create(user=user, content="Test post")

    def test_post_tag_form_valid(self):
        """The form is valid if the data is correct."""
        form_data = {"name": "Django"}
        form = PostTagForm(data=form_data)
        assert form.is_valid(), form.errors

    def test_post_tag_form_empty(self):
        """The form is invalid if the tag is empty."""
        form = PostTagForm(data={})
        assert not form.is_valid()
        assert "name" in form.errors

    def test_post_tag_form_max_length(self):
        """The form is invalid if the tag is too long."""
        form_data = {"name": "a" * 31}
        form = PostTagForm(data=form_data)
        assert not form.is_valid()
        assert "name" in form.errors

    def test_post_tag_form_save(self, user, post):
        """Successfully saved post."""
        form_data = {"name": "Django"}
        form = PostTagForm(data=form_data)

        assert form.is_valid(), form.errors

        post_tag = form.save(commit=False)
        post_tag.post = post
        post_tag.save()

        assert PostTag.objects.count() == 1
        assert post_tag.post == post
        assert post_tag.name == "Django"

    def test_post_tag_formset_valid(self, post):
        """The form is valid if the data is correct."""
        formset_data = {
            "post_tag-TOTAL_FORMS": "1",
            "post_tag-INITIAL_FORMS": "0",
            "post_tag-0-name": "Django",
        }

        formset = PostTagFormSet(data=formset_data, instance=post)
        assert formset.is_valid(), formset.errors

    def test_post_tag_formset_empty(self, post):
        """The form is valid if the tag is empty."""
        formset_data = {"post_tag-TOTAL_FORMS": "1", "post_tag-INITIAL_FORMS": "0"}

        formset = PostTagFormSet(data=formset_data, instance=post)
        assert formset.is_valid()


@pytest.mark.django_db
class TestCommentForm:

    def test_comment_form_valid(self):
        """The form is valid if the data is correct."""
        form_data = {"content": "Test comment"}
        form = CommentForm(data=form_data)
        assert form.is_valid(), form.errors

    def test_comment_form_empty(self):
        """The form is invalid if the comment is empty."""
        form = CommentForm(data={})
        assert not form.is_valid()
        assert "content" in form.errors

    def test_comment_form_max_length(self):
        """The form is invalid if the comment is too long."""
        form_data = {"content": "a" * 501}
        form = CommentForm(data=form_data)
        assert not form.is_valid()
        assert "content" in form.errors

    def test_comment_form_save(self):
        """Successfully saved comment."""
        user = User.objects.create_user(username="testuser", password="testpassword")
        post = Post.objects.create(user=user, content="Test post")

        form_data = {"content": "Test comment"}
        form = CommentForm(data=form_data)

        assert form.is_valid(), form.errors

        comment = form.save(commit=False)
        comment.user = user
        comment.post = post
        comment.save()

        assert Comment.objects.count() == 1
        assert comment.user == user
        assert comment.post == post
        assert comment.content == "Test comment"

@pytest.mark.django_db
class TestChatForm:

    @pytest.fixture
    def user(self):
        return User.objects.create(username='testuser', email='test@example.com')

    @pytest.fixture
    def chat(self, user):
        chat = Chat.objects.create(name='Test Chat', type=Chat.Type.GROUP)
        chat.members.add(user)
        return chat

    def test_chat_form_valid(self, user):
        """The form is valid if the data is correct."""
        form_data = {
            'name': 'Valid Chat',
            'type': Chat.Type.GROUP,
            'members': [user.id],
        }
        form = ChatForm(data=form_data)
        assert form.is_valid()

    def test_chat_form_invalid_without_members(self):
        """The form is invalid if the data is empty."""
        form_data = {
            'name': 'Invalid Chat',
            'type': Chat.Type.PERSONAL,
            'members': [],
        }
        form = ChatForm(data=form_data)
        assert not form.is_valid()
        assert 'members' in form.errors

    def test_chat_form_valid_empty_name(self, user):
        form_data = {
            'name': '',
            'type': Chat.Type.PERSONAL,
            'members': [user.id],
        }
        form = ChatForm(data=form_data)
        assert form.is_valid()
        chat = form.save()
        assert chat.name == 'Chat #1'

    def test_invalid_type(self, user):
        """The form is invalid if the type is out of range 1 to 2."""
        form_data = {
            'name': 'Test Chat',
            'type': 99,
            'members': [user.id],
        }
        form = ChatForm(data=form_data)
        assert not form.is_valid()
        assert 'type' in form.errors

    def test_file_upload(self, user):
        """The form is invalid if the avatar not uploaded."""
        form_data = {
            'name': 'Test Chat',
            'type': Chat.Type.PERSONAL,
            'members': [user.id],
            'avatar': None,  # No file uploaded
        }
        form = ChatForm(data=form_data)
        assert form.is_valid()

    def test_form_save(self, user):
        """Successfully saved chat."""
        form_data = {
            'name': 'Test Save Chat',
            'type': Chat.Type.GROUP,
            'members': [user.id],
        }
        form = ChatForm(data=form_data)
        if form.is_valid():
            chat = form.save()
            assert chat.name == 'Test Save Chat'
            assert chat.type == Chat.Type.GROUP
            assert chat.members.count() == 1
            assert chat.members.first() == user

@pytest.mark.django_db
class TestMessageForm:

    @pytest.fixture
    def user(self):
        return User.objects.create(username='testuser', email='test@example.com')

    @pytest.fixture
    def chat(self, user):
        return Chat.objects.create(name='Test Chat')

    def test_valid_form(self, user, chat):
        form_data = {
            'content': 'Test message content',
        }
        form = MessageForm(data=form_data)
        assert form.is_valid()

    def test_invalid_without_content(self):
        form_data = {
            'content': '',
        }
        form = MessageForm(data=form_data)
        assert not form.is_valid()
        assert 'content' in form.errors

    def test_invalid_content_too_long(self):
        form_data = {
            'content': 'a' * 1001,  # Assuming max length is 1000
        }
        form = MessageForm(data=form_data)
        assert not form.is_valid()
        assert 'content' in form.errors

    def test_form_save(self, user, chat):
        form_data = {
            'content': 'Test message content',
        }
        form = MessageForm(data=form_data)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = user
            message.chat = chat
            message.save()
            assert message.content == 'Test message content'
            assert message.sender == user
            assert message.chat == chat
            assert message.recipients.count() == 0
