from django.shortcuts import redirect
from django.urls import path, include
from api.views import (
    RootAPI,
    SignupAPI, LoginAPI, LogoutAPI, UserProfileAPI, UserPostsAPI, PostDetailAPI,
    PostCommentsAPI, CommentDetailAPI, PostTagsAPI, TagDetailAPI, CommentTagsAPI,
    CommentTagDetailAPI, PostLikeAPI, CommentLikeAPI, UserFollowingAPI, FollowingsAPI,
    FollowersAPI, InboxMessagesAPI, SentMessagesAPI, MessageAPI, MessageDetailAPI
)

urlpatterns = [
    path('v1/', include([
        path('', lambda request: redirect('')),
        path('', RootAPI.as_view(), name='api_root'),
        # 3.2.1 Реєстрація та аутентифікація
        path('signup/', SignupAPI.as_view(), name='signup_api'),
        path('login/', LoginAPI.as_view(), name='login_api'),
        path('logout/', LogoutAPI.as_view(), name='logout_api'),

        # 3.2.2 Профіль користувача
        path('users/<int:user_id>/profile/', UserProfileAPI.as_view(), name='user_profile_api'),

        # 3.2.4 Пости
        path('users/<int:user_id>/posts/', UserPostsAPI.as_view(), name='user_posts_api'),
        path('users/<int:user_id>/posts/<int:post_id>/', PostDetailAPI.as_view(), name='post_detail_api'),

        # 3.2.5 Коментарі
        path('posts/<int:post_id>/comments/', PostCommentsAPI.as_view(), name='post_comments_api'),
        path('posts/<int:post_id>/comments/<int:comment_id>/', CommentDetailAPI.as_view(), name='comment_detail_api'),

        # 3.2.6 Теги (для постов и комментариев)
        path('users/<int:user_id>/posts/<int:post_id>/tags/', PostTagsAPI.as_view(), name='post_tags_api'),
        path('users/<int:user_id>/posts/<int:post_id>/tags/<int:tag_id>/', TagDetailAPI.as_view(), name='tag_detail_api'),

        path('users/<int:user_id>/comments/<int:comment_id>/tags/', CommentTagsAPI.as_view(), name='comment_tags_api'),
        path('users/<int:user_id>/comments/<int:comment_id>/tags/<int:tag_id>/', CommentTagDetailAPI.as_view(), name='comment_tag_detail_api'),

        # 3.2.7 Лайки (Діслайки)
        path('users/<int:user_id>/posts/<int:post_id>/like/<int:value>/', PostLikeAPI.as_view(), name='like_post_api'),
        path('users/<int:user_id>/posts/<int:post_id>/like/', PostLikeAPI.as_view(), name='delete_like_post_api'),

        path('users/<int:user_id>/comments/<int:comment_id>/like/<int:value>/', CommentLikeAPI.as_view(), name='like_comment_api'),
        path('users/<int:user_id>/comments/<int:comment_id>/like/', CommentLikeAPI.as_view(), name='delete_like_comment_api'),

        # 3.2.8 Підписка
        path('users/<int:user_id>/follow/<int:following_id>/', UserFollowingAPI.as_view(), name='create_following_api'),
        path('users/<int:user_id>/followings/', FollowingsAPI.as_view(), name='view_followings_api'),
        path('users/<int:user_id>/followers/', FollowersAPI.as_view(), name='view_followers_api'),

        # 3.2.9 Повідомлення
        path('users/<int:user_id>/messages/inbox/', InboxMessagesAPI.as_view(), name='inbox_messages_api'),
        path('users/<int:user_id>/messages/sent/', SentMessagesAPI.as_view(), name='sent_messages_api'),
        path('users/<int:user_id>/messages/', MessageAPI.as_view(), name='create_message_api'),
        path('users/<int:user_id>/messages/<int:message_id>/', MessageDetailAPI.as_view(), name='edit_message_api')
    ]), name="api_v1")
]
