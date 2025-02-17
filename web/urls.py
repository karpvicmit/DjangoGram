from django.urls import path
from django.shortcuts import redirect
from web.views import (
    SignupView, LoginView, LogoutView,
    ProfileView, EditProfileView, DeleteProfileView, UserProfileView,
    FeedView,
    PostDetailView, CreatePostView, EditPostView, DeletePostView,
    CreatePostImageForm,
    CreatePostTagForm,
    CreateCommentView, EditCommentView, CommentFeedView, DeleteCommentView,
    CreateLikePostView, DeleteLikePostView,
    CreateLikeCommentView, DeleteLikeCommentView,
    CreateFollowingView, DeleteFollowingView, FollowingsView, FollowersView,
    ChatListView, ChatDetailView, CreateChatView, EditChatView, DeleteChatView,
    CreateMessageView, EditMessageView, DeleteMessageView
)

urlpatterns = [
    path('', lambda request: redirect('login')),

    # 3.1.2 Профіль користувача
    path('profile/', ProfileView.as_view(), name='profile'),
    path('users/<int:user_id>/profile/', UserProfileView.as_view(), name='user_profile'),
    path('profile/edit/', EditProfileView.as_view(), name='edit_profile'),
    path('profile/delete/', DeleteProfileView.as_view(), name='delete_profile'),

    # 3.1.3 Стрічка
    path('feed/', FeedView.as_view(), name='feed'),

    # 3.1.4 Пости
    path('posts/create/', CreatePostView.as_view(), name='create_post'),
    path('posts/<int:post_id>/', PostDetailView.as_view(), name='post_detail'),
    path('posts/<int:post_id>/edit/', EditPostView.as_view(), name='edit_post'),
    path('posts/<int:post_id>/delete/', DeletePostView.as_view(), name='delete_post'),

    path('posts/image/create/', CreatePostImageForm.as_view(), name='create_post_image_form'),

    # 3.1.5 Коментарі
    path('posts/<int:post_id>/comments/', CommentFeedView.as_view(), name='comments'),
    path('posts/<int:post_id>/comments/create/', CreateCommentView.as_view(), name='create_comment'),
    path('posts/<int:post_id>/comments/<int:comment_id>/edit/', EditCommentView.as_view(), name='edit_comment'),
    path('posts/<int:post_id>/comments/<int:comment_id>/delete/',DeleteCommentView.as_view(), name='delete_comment'),

    # 3.1.6 Теги
    # path('posts/<int:post_id>/tags/create/', TagPostView.as_view(), name='create_tag_post'),
    # path('posts/<int:post_id>/tags/<int:tag_id>/edit/', EditTagPostView.as_view(), name='edit_tag_post'),
    # path('posts/<int:post_id>/tags/<int:tag_id>/delete/', EditTagPostView.as_view(), name='delete_tag_post'),
    #
    path('posts/tag/create/', CreatePostTagForm.as_view(), name='create_post_tag_form'),
    #
    # path('comments/<int:comment_id>/tags/create/', TagCommentView.as_view(), name='create_tag_comment'),
    # path('comments/<int:comment_id>/tags/<int:tag_id>/edit/', EditTagCommentView.as_view(), name='edit_tag_comment'),
    # path('comments/<int:comment_id>/tags/<int:tag_id>/delete/', EditTagCommentView.as_view(), name='delete_tag_comment'),

    # 3.1.7 Лайки
    path('posts/<int:post_id>/like/create/', CreateLikePostView.as_view(), name='create_like_post'),
    path('posts/<int:post_id>/like/delete/', DeleteLikePostView.as_view(), name='delete_like_post'),
    path('comments/<int:comment_id>/like/create/', CreateLikeCommentView.as_view(), name='create_like_comment'),
    path('comments/<int:comment_id>/like/delete/', DeleteLikeCommentView.as_view(), name='delete_like_comment'),

    # 3.1.8 Підписка
    path('followings/<int:following_id>/create/', CreateFollowingView.as_view(), name='create_following'),
    path('followings/<int:following_id>/delete/', DeleteFollowingView.as_view(), name='delete_following'),
    path('followings/', FollowingsView.as_view(), name='view_followings'),
    path('followers/', FollowersView.as_view(), name='view_followers'),

    # 3.1.9 Чати
    path('chats/', ChatListView.as_view(), name='chat_list'),
    path('chats/create/', CreateChatView.as_view(), name='chat_create'),
    path('chats/<int:chat_id>/', ChatDetailView.as_view(), name='chat_detail'),
    path('chats/<int:chat_id>/edit/', EditChatView.as_view(), name='chat_edit'),
    path('chats/<int:chat_id>/delete/', DeleteChatView.as_view(), name='chat_delete'),

    # 3.1.10 Повідомлення
    path('chats/<int:chat_id>/message/create/', CreateMessageView.as_view(), name='create_message'),
    path('messages/<int:message_id>/edit/', EditMessageView.as_view(), name='edit_message'),
    path('messages/<int:message_id>/delete/', DeleteMessageView.as_view(), name='delete_message'),
]

urls_reg = [
    # 3.1.1 Реєстрація та аутентифікація
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
