from django.shortcuts import redirect
from django.urls import path, include
from api.views import (
    RootAPI,
    SignupView, LoginView, LogoutView, ProfileView, PostView,
    CommentView, PostTagView, CommentTagView,
    PostLikeView, CommentLikeView,
    FollowView,
    ChatView, MessageView, FollowingsView, FollowersView)

urlpatterns = [
    path('v1/', include([
        path('', lambda request: redirect('')),
        path('', RootAPI.as_view(), name='api_root'),
        # 3.2.1 Реєстрація та аутентифікація
        path('signup/', SignupView.as_view(), name='signup_api'),
        path('login/', LoginView.as_view(), name='login_api'),
        path('logout/', LogoutView.as_view(), name='logout_api'),

        # 3.2.2 Профіль користувача
        path('users/<int:user_id>/profile/', ProfileView.as_view(), name='user_profile_api'),

        # 3.2.4 Пости
        path('users/<int:user_id>/posts/', PostView.as_view(), name='posts_api'),
        path('users/<int:user_id>/posts/<int:post_id>/', PostView.as_view(), name='edit_posts_api'),


        # 3.2.5 Коментарі
        path('posts/<int:post_id>/comments/', CommentView.as_view(), name='comments_api'),
        path('posts/<int:post_id>/comments/<int:comment_id>/', CommentView.as_view(), name='edit_comments_api'),

        # 3.2.6 Теги
        path('posts/<int:post_id>/tags/', PostTagView.as_view(), name='post_tags_api'),
        path('posts/<int:post_id>/tags/<int:tag_id>/', PostTagView.as_view(), name='edit_post_tags_api'),

        path('comments/<int:comment_id>/tags/', CommentTagView.as_view(), name='comment_tags_api'),
        path('comments/<int:comment_id>/tags/<int:tag_id>/', CommentTagView.as_view(), name='edit_comment_tags_api'),

        # 3.2.7 Лайки
        path('posts/<int:post_id>/likes/', PostLikeView.as_view(), name='get_likes_post_api'),
        path('users/<int:user_id>/posts/<int:post_id>/like/', PostLikeView.as_view(), name='like_post_api'),

        path('comments/<int:comment_id>/likes/', CommentLikeView.as_view(), name='get_likes_comment_api'),
        path('users/<int:user_id>/comments/<int:comment_id>/like/', CommentLikeView.as_view(), name='like_comment_api'),

        # 3.2.8 Підписка
        path('users/<int:user_id>/followings/<int:following_id>/', FollowView.as_view(), name='follow_api'),
        path('users/<int:user_id>/followings/', FollowingsView.as_view(), name='followings_api'),
        path('users/<int:user_id>/followers/', FollowersView.as_view(), name='followers_api'),

        # 3.2.9 Чати
        path('users/<int:user_id>/chats/', ChatView.as_view(), name='chat_api'),
        path('chats/<int:chat_id>/', ChatView.as_view(), name='edit_chat_api'),

        # 3.2.10 Повідомлення
        path('users/<int:user_id>/chats/<int:chat_id>/messages/', MessageView.as_view(), name='message_api'),
        path('messages/<int:message_id>/', MessageView.as_view(), name='edit_message_api')
    ]), name="api_v1")
]
