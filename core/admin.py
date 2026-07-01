from django.contrib import admin
from .models import Post, Comment, Profile, PostImage, PostLike, CommentLike, PostTag, CommentTag, Follow, Message

admin.site.register(Post)
admin.site.register(Comment)
admin.site.register(Profile)
admin.site.register(PostImage)
admin.site.register(PostLike)
admin.site.register(CommentLike)
admin.site.register(PostTag)
admin.site.register(CommentTag)
admin.site.register(Follow)
admin.site.register(Message)
