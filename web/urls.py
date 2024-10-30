from django.urls import path
from django.shortcuts import redirect
from web.views import (
    SignupView, LoginView, LogoutView, ProfileView, EditProfileView, UserProfileView,
    FeedView, PostView, EditPostView, CommentView, EditCommentView, TagPostView,
    EditTagPostView, TagCommentView, EditTagCommentView, LikePostView, LikeCommentView,
    FollowingView, InboxMessagesView, SentMessagesView, MessageView, EditMessageView
)

from django.conf import settings
from django.conf.urls import include

urlpatterns = [
    path('', lambda request: redirect('login')),
    # 3.1.1 Реєстрація та аутентифікація
    path('auth/signup/', SignupView.as_view(), name='signup'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),

    # 3.1.2 Профіль користувача
    path('profile/', ProfileView.as_view(), name='current_user_profile'),
    path('users/<int:user_id>/profile/', UserProfileView.as_view(), name='user_profile'),
    path('profile/create/', ProfileView.as_view(), name='create_profile'),
    path('profile/edit/', EditProfileView.as_view(), name='edit_profile'),
    path('profile/delete/', ProfileView.as_view(), name='delete_profile'),

    # 3.1.3 Стрічка
    path('feed/', FeedView.as_view(), name='feed'),

    # 3.1.4 Пости
    path('posts/', PostView.as_view(), name='current_user_posts'),
    path('users/<int:user_id>/posts/', PostView.as_view(), name='user_posts'),
    path('posts/create/', PostView.as_view(), name='create_post'),
    path('posts/<int:post_id>/edit/', EditPostView.as_view(), name='edit_post'),
    path('posts/<int:post_id>/delete/', EditPostView.as_view(), name='delete_post'),

    # 3.1.5 Коментарі
    path('posts/<int:post_id>/comments/create/', CommentView.as_view(), name='create_comment'),
    path('posts/<int:post_id>/comments/<int:comment_id>/edit/', EditCommentView.as_view(), name='edit_comment'),
    path('posts/<int:post_id>/comments/<int:comment_id>/delete/', EditCommentView.as_view(), name='delete_comment'),

    # 3.1.6 Теги
    path('posts/<int:post_id>/tags/create/', TagPostView.as_view(), name='create_tag_post'),
    path('posts/<int:post_id>/tags/<int:tag_id>/edit/', EditTagPostView.as_view(), name='edit_tag_post'),
    path('posts/<int:post_id>/tags/<int:tag_id>/delete/', EditTagPostView.as_view(), name='delete_tag_post'),

    path('comments/<int:comment_id>/tags/create/', TagCommentView.as_view(), name='create_tag_comment'),
    path('comments/<int:comment_id>/tags/<int:tag_id>/edit/', EditTagCommentView.as_view(), name='edit_tag_comment'),
    path('comments/<int:comment_id>/tags/<int:tag_id>/delete/', EditTagCommentView.as_view(), name='delete_tag_comment'),

    # 3.1.7 Лайки (Діслайки)
    path('posts/<int:post_id>/like/<int:value>/', LikePostView.as_view(), name='like_post'),
    path('posts/<int:post_id>/like/delete/', LikePostView.as_view(), name='delete_like_post'),
    path('comments/<int:comment_id>/like/<int:value>/', LikeCommentView.as_view(), name='like_comment'),
    path('comments/<int:comment_id>/like/delete', LikeCommentView.as_view(), name='delete_like_comment'),

    # 3.1.8 Підписка
    path('followings/<int:following_id>/', FollowingView.as_view(), name='create_following'),
    path('followings/<int:following_id>/delete/', FollowingView.as_view(), name='delete_following'),
    path('followings/', FollowingView.as_view(), name='view_followings'),
    path('followers/', FollowingView.as_view(), name='view_followers'),

    # 3.1.9 Повідомлення
    path('messages/inbox/', InboxMessagesView.as_view(), name='inbox_messages'),
    path('messages/sent/', SentMessagesView.as_view(), name='sent_messages'),
    path('messages/create/', MessageView.as_view(), name='create_message'),
    path('messages/<int:message_id>/edit/', EditMessageView.as_view(), name='edit_message'),
    path('messages/<int:message_id>/delete/', EditMessageView.as_view(), name='delete_message'),
]

if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]