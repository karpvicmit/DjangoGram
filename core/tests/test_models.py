import pytest
from core.models import User, Profile, Post, PostImage, PostLike, Comment, CommentLike, PostTag, CommentTag, Follow, Chat, Message

@pytest.mark.django_db
def test_user_creation():
    user = User.objects.create_user(username='testuser', password='testpass')
    assert user.username == 'testuser'
    assert user.is_confirmed is False

@pytest.mark.django_db
def test_profile_creation():
    user = User.objects.create_user(username='testuser', password='testpass', first_name='John', last_name='Doe')
    profile = Profile.objects.create(user=user, full_name=user.get_full_name())
    assert profile.user == user
    assert profile.full_name == 'John Doe'
    assert profile.bio == ''

@pytest.mark.django_db
def test_post_creation():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post content')
    assert post.user == user
    assert post.content == 'Test post content'
    assert post.created_at is not None

@pytest.mark.django_db
def test_post_image_creation():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post')
    post_image = PostImage.objects.create(post=post, image_url='path/to/image.jpg')
    assert post_image.post == post
    assert post_image.image_url == 'path/to/image.jpg'

@pytest.mark.django_db
def test_post_like():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post')
    like = PostLike.objects.create(user=user, post=post)
    assert like.user == user
    assert like.post == post

@pytest.mark.django_db
def test_comment_creation():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post')
    comment = Comment.objects.create(user=user, post=post, content='Test comment')
    assert comment.user == user
    assert comment.post == post
    assert comment.content == 'Test comment'
    assert comment.created_at is not None

@pytest.mark.django_db
def test_comment_like():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post')
    comment = Comment.objects.create(user=user, post=post, content='Test comment')
    like = CommentLike.objects.create(user=user, comment=comment)
    assert like.user == user
    assert like.comment == comment

@pytest.mark.django_db
def test_post_tag_creation():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post')
    tag = PostTag.objects.create(name='Django', post=post)
    assert tag.name == 'Django'
    assert tag.post == post

@pytest.mark.django_db
def test_comment_tag_creation():
    user = User.objects.create_user(username='testuser', password='testpass')
    post = Post.objects.create(user=user, content='Test post')
    comment = Comment.objects.create(user=user, post=post, content='Test comment')
    tag = CommentTag.objects.create(name='Python', comment=comment)
    assert tag.name == 'Python'
    assert tag.comment == comment

@pytest.mark.django_db
def test_follow():
    user1 = User.objects.create_user(username='user1', password='testpass')
    user2 = User.objects.create_user(username='user2', password='testpass')
    follow = Follow.objects.create(user_follower=user1, user_following=user2)
    assert follow.user_follower == user1
    assert follow.user_following == user2
    assert follow.created_at is not None

@pytest.mark.django_db
def test_chat_creation():
    user1 = User.objects.create_user(username='user1', password='testpass')
    user2 = User.objects.create_user(username='user2', password='testpass')
    chat = Chat.objects.create(type=Chat.Type.PERSONAL, name='Test Chat')
    chat.members.add(user1, user2)
    assert chat.type == Chat.Type.PERSONAL
    assert chat.name == 'Test Chat'
    assert user1 in chat.members.all()
    assert user2 in chat.members.all()

@pytest.mark.django_db
def test_message_creation():
    user1 = User.objects.create_user(username='user1', password='testpass')
    user2 = User.objects.create_user(username='user2', password='testpass')
    chat = Chat.objects.create(type=Chat.Type.PERSONAL)
    chat.members.add(user1, user2)
    message = Message.objects.create(chat=chat, sender=user1, content='Hello!')
    message.recipients.add(user2)
    assert message.chat == chat
    assert message.sender == user1
    assert message.content == 'Hello!'
    assert message.status == Message.Status.SENT
    assert user2 in message.recipients.all()
