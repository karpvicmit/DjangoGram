from django.shortcuts import redirect
from django.urls import path, include
from api.views import (
    RootAPI,
    SignupView, LoginView, LogoutView, ProfileView,
    PostListView, PostDetailView,
    CommentListView, CommentDetailView,
    PostTagListView, PostTagDetailView,
    CommentTagListView, CommentTagDetailView,
    PostLikeView, CommentLikeView,
    FollowView,
    ChatView, MessageView, FollowingsView, FollowersView, )

app_name = 'api'

urlpatterns = [
    path('v1/', include([
        path('', lambda request: redirect('')),
        path('', RootAPI.as_view(), name='root'),
        # 3.2.1 Реєстрація та аутентифікація
        path('signup/', SignupView.as_view(), name='signup'),
        path('login/', LoginView.as_view(), name='login'),
        path('logout/', LogoutView.as_view(), name='logout'),

        # 3.2.2 Профіль користувача
        path('users/<int:user_id>/profile/', ProfileView.as_view(), name='profile'),

        # 3.2.4 Пости
        path('users/<int:user_id>/posts/', PostListView.as_view(), name='posts-list'),
        path('posts/<int:post_id>/', PostDetailView.as_view(), name='posts-detail'),


        # 3.2.5 Коментарі
        path('posts/<int:post_id>/comments/', CommentListView.as_view(), name='comments-list'),
        path('comments/<int:comment_id>/', CommentDetailView.as_view(), name='comments-detail'),

        # 3.2.6 Теги
        path('posts/<int:post_id>/tags/', PostTagListView.as_view(), name='post-tags-list'),
        path('posttags/<int:tag_id>/', PostTagDetailView.as_view(), name='post-tags-detail'),

        path('comments/<int:comment_id>/tags/', CommentTagListView.as_view(), name='comment-tags-list'),
        path('commenttags/<int:tag_id>/', CommentTagDetailView.as_view(), name='comment-tags-detail'),

        # 3.2.7 Лайки
        path('posts/<int:post_id>/likes/', PostLikeView.as_view(), name='get_likes_post'),
        path('users/<int:user_id>/posts/<int:post_id>/like/', PostLikeView.as_view(), name='like_post'),

        path('comments/<int:comment_id>/likes/', CommentLikeView.as_view(), name='get_likes_comment'),
        path('users/<int:user_id>/comments/<int:comment_id>/like/', CommentLikeView.as_view(), name='like_comment'),

        # 3.2.8 Підписка
        path('users/<int:user_id>/followings/<int:following_id>/', FollowView.as_view(), name='follow'),
        path('users/<int:user_id>/followings/', FollowingsView.as_view(), name='followings'),
        path('users/<int:user_id>/followers/', FollowersView.as_view(), name='followers'),

        # 3.2.9 Чати
        path('users/<int:user_id>/chats/', ChatView.as_view(), name='chat'),
        path('chats/<int:chat_id>/', ChatView.as_view(), name='edit_chat'),

        # 3.2.10 Повідомлення
        path('users/<int:user_id>/chats/<int:chat_id>/messages/', MessageView.as_view(), name='message'),
        path('messages/<int:message_id>/', MessageView.as_view(), name='edit_message')
    ]), name="api_v1")
]
