from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    is_confirmed = models.BooleanField(default=False)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    full_name = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True, null=True, max_length=1000)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class PostImage(models.Model):
    post = models.ForeignKey(Post, related_name='post_image', on_delete=models.CASCADE)
    image_url = models.ImageField(upload_to='posts/images/')

class PostLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

class CommentLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE)

class PostTag(models.Model):
    name = models.CharField(max_length=30)
    post = models.ForeignKey(Post, related_name='post_tag', on_delete=models.CASCADE)

class CommentTag(models.Model):
    name = models.CharField(max_length=30)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE)

class Follow(models.Model):
    user_follower = models.ForeignKey(User, related_name='following', on_delete=models.CASCADE)
    user_following = models.ForeignKey(User, related_name='followers', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

class Chat(models.Model):
    class Type(models.IntegerChoices):
        PERSONAL = 1, 'Personal'
        GROUP = 2, 'Group',

    type = models.IntegerField(
        choices=Type,
        default=Type.PERSONAL,
    )
    members = models.ManyToManyField(User)
    name = models.CharField(max_length=30, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, default='/static/images/avatar_default.png')


class Message(models.Model):
    class Status(models.TextChoices):
        SENT = "0", "Sent"
        DELIVERED = "1", "Delivered"
        UNSUCCESS = "2", "Error"

    status = models.CharField(
        max_length=1,
        choices=Status,
        default=Status.SENT,
    )
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, default=1)  # До якого чату належить
    sender = models.ForeignKey(User, related_name='sender', on_delete=models.CASCADE)
    recipients = models.ManyToManyField(User, related_name='recipients')
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

