from django.http import JsonResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from core.models import Profile, User, PostImage, Post, Comment, PostLike, CommentLike, Follow, Chat, Message, PostTag, \
    CommentTag
from api.serializers import UserSerializer, LoginSerializer, ProfileSerializer, PostSerializer, CommentSerializer, \
    CommentTagSerializer, PostTagSerializer, PostLikeSerializer, CommentLikeSerializer, \
    MessageSerializer, ChatSerializer, FollowingSerializer, FollowerSerializer, FollowSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404


class RootAPI(APIView):
    def get(self, request):
        return JsonResponse({
            "message": "Welcome to DjangoGramm API v1",
            "version": "v1",
        })

# 3.2.1 Signup, Login, Logout
class SignupView(APIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            "user": UserSerializer(user).data,
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        }, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data
        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        }, status=status.HTTP_200_OK)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "Authentication credentials were not provided."},
                            status=status.HTTP_401_UNAUTHORIZED)

        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"detail": "You have successfully logged out."}, status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response({"error": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST)


# 3.2.2 Profile
class ProfileView(APIView):
    def get(self, request, user_id: int):
        profile = get_object_or_404(Profile, user_id=user_id)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    def post(self, request, user_id: int):
        data = request.data.copy()
        data["user"] = user_id
        if data['full_name'] == '':
            user = request.user
            data['full_name'] = user.get_full_name()

        serializer = ProfileSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Profile created successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, user_id: int):
        profile = get_object_or_404(Profile, user_id=user_id)
        serializer = ProfileSerializer(profile, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Profile updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, user_id: int):
        profile = get_object_or_404(Profile, user_id=user_id)
        profile.delete()
        return Response({"message": "Profile deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

# 3.2.4 Posts
class PostListView(APIView):
    def get(self, request, user_id: int):
        posts = Post.objects.filter(user_id=user_id).prefetch_related('post_image')
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)

    def post(self, request, user_id: int):
        data = request.data.copy()
        data["user"] = user_id
        serializer = PostSerializer(data=data)

        if serializer.is_valid():
            post = serializer.save()
            images = request.FILES.getlist("images")
            for image in images:
                PostImage.objects.create(post=post, image_url=image)
            return Response({"message": "Post created successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PostDetailView(APIView):
    def get(self, request, post_id: int):
        post = get_object_or_404(Post, id=post_id)
        serializer = PostSerializer(post)
        return Response(serializer.data)

    def put(self, request, post_id: int):
        post = get_object_or_404(Post, id=post_id)
        serializer = PostSerializer(post, data=request.data, partial=True)

        if serializer.is_valid():
            post = serializer.save()
            images = request.FILES.getlist("images")
            if images:
                post.post_image.all().delete()
                for image in images:
                    PostImage.objects.create(post=post, image_url=image)
            return Response({"message": "Post updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, post_id: int):
        post = get_object_or_404(Post, id=post_id)
        post.delete()
        return Response({"message": "Post deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


# 3.2.5 Comments
class CommentListView(APIView):
    def get(self, request, post_id: int):
        comments = Comment.objects.filter(post_id=post_id)
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    def post(self, request, post_id: int):
        data = request.data.copy()
        data["post"] = post_id
        serializer = CommentSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Comment added successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CommentDetailView(APIView):
    def get(self, request, comment_id: int):
        comment = get_object_or_404(Comment, id=comment_id)
        serializer = CommentSerializer(comment)
        return Response(serializer.data)

    def put(self, request, comment_id: int):
        comment = get_object_or_404(Comment, id=comment_id)
        serializer = CommentSerializer(comment, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Comment updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, comment_id: int):
        comment = get_object_or_404(Comment, id=comment_id)
        comment.delete()
        return Response({"message": "Comment deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

# 3.2.6 Tags
class PostTagListView(APIView):
    def get(self, request, post_id: int):
        post = get_object_or_404(Post, id=post_id)
        tags = PostTag.objects.filter(post_id=post_id)
        serializer = PostTagSerializer(tags, many=True)
        return Response(serializer.data)

    def post(self, request, post_id: int):
        data = request.data.copy()
        data["post"] = post_id
        serializer = PostTagSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Tag added successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PostTagDetailView(APIView):

    def get(self, request, tag_id: int):
        tag = get_object_or_404(PostTag, id=tag_id)
        serializer = PostTagSerializer(tag)
        return Response(serializer.data)

    def put(self, request, tag_id: int):
        tag = get_object_or_404(PostTag, id=tag_id)
        serializer = PostTagSerializer(tag, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Tag updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, tag_id: int):
        tag = get_object_or_404(PostTag, id=tag_id)
        tag.delete()
        return Response({"message": "Tag deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

class CommentTagListView(APIView):
    def get(self, request, comment_id: int):
        tags = CommentTag.objects.filter(comment_id=comment_id)
        serializer = CommentTagSerializer(tags, many=True)
        return Response(serializer.data)

    def post(self, request, comment_id: int):
        data = request.data.copy()
        data["comment"] = comment_id
        serializer = CommentTagSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Tag added successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CommentTagDetailView(APIView):
    def get(self, request, tag_id: int):
        tag = get_object_or_404(CommentTag, id=tag_id)
        serializer = CommentTagSerializer(tag)
        return Response(serializer.data)

    def put(self, request, tag_id: int):
        tag = get_object_or_404(CommentTag, id=tag_id)
        serializer = CommentTagSerializer(tag, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Tag updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, tag_id: int):
        tag = get_object_or_404(CommentTag, id=tag_id)
        tag.delete()
        return Response({"message": "Tag deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

# 3.2.7 Likes
class PostLikeView(APIView):
    def get(self, request, post_id: int):
        likes = PostLike.objects.filter(post_id=post_id)
        serializer = PostLikeSerializer(likes, many=True)
        return Response(serializer.data)

    def post(self, request, post_id: int):
        user_id = request.user.id

        if PostLike.objects.filter(user_id=user_id, post_id=post_id).exists():
            return Response({"error": "Like already exists."}, status=status.HTTP_400_BAD_REQUEST)

        data = {"user": user_id, "post": post_id}
        serializer = PostLikeSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Like added successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, post_id: int):
        user_id = request.user.id
        like = get_object_or_404(PostLike, user_id=user_id, post_id=post_id)
        like.delete()
        return Response({"message": "Like removed successfully."}, status=status.HTTP_204_NO_CONTENT)

class CommentLikeView(APIView):
    def get(self, request, comment_id: int):
        likes = CommentLike.objects.filter(comment_id=comment_id)
        serializer = CommentLikeSerializer(likes, many=True)
        return Response(serializer.data)

    def post(self, request, comment_id: int):
        user_id = request.user.id

        if CommentLike.objects.filter(user_id=user_id, comment_id=comment_id).exists():
            return Response({"error": "Like already exists."}, status=status.HTTP_400_BAD_REQUEST)

        data = {"user": user_id, "comment": comment_id}
        serializer = CommentLikeSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Like added successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, comment_id: int):
        user_id = request.user.id
        like = get_object_or_404(CommentLike, user_id=user_id, comment_id=comment_id)
        like.delete()
        return Response({"message": "Like removed successfully."}, status=status.HTTP_204_NO_CONTENT)

# 3.2.8 Follow
class FollowView(APIView):
    def post(self, request, following_id: int):
        user_id = request.user.id

        if Follow.objects.filter(user_follower=user_id, user_following=following_id).exists():
            return Response({"error": "Follow already exists."}, status=status.HTTP_400_BAD_REQUEST)

        data = {"user_follower": user_id, "user_following": following_id}
        serializer = FollowSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Follow added successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, following_id: int):
        user_id = request.user.id
        follow = get_object_or_404(Follow, user_follower=user_id, user_following=following_id)
        follow.delete()
        return Response({"message": "Follow removed successfully."}, status=status.HTTP_204_NO_CONTENT)

class FollowingsView(APIView):
    def get(self, request):
        user_id = request.user.id
        follows = Follow.objects.filter(user_follower=user_id).select_related("user_following")
        serializer = FollowingSerializer(follows, many=True)
        return Response(serializer.data)

class FollowersView(APIView):
    def get(self, request):
        user_id = request.user.id
        follows = Follow.objects.filter(user_following=user_id).select_related("user_follower")
        serializer = FollowerSerializer(follows, many=True)
        return Response(serializer.data)

# 3.1.9 Chats
class ChatListCreateView(APIView):
    def get(self, request):
        user_id = request.user.id
        chats = Chat.objects.filter(members__id=user_id)
        serializer = ChatSerializer(chats, many=True)
        return Response(serializer.data)

    def post(self, request):
        user_id = request.user.id
        data = request.data.copy()
        data["members"] = [user_id] + data.get("members", [])
        serializer = ChatSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Chat created successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChatUpdateDeleteView(APIView):
    def put(self, request, chat_id: int):
        chat = get_object_or_404(Chat, id=chat_id)
        serializer = ChatSerializer(chat, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Chat updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, chat_id: int):
        chat = get_object_or_404(Chat, id=chat_id)
        chat.delete()
        return Response({"message": "Chat deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

# 3.2.10 Messages
class MessageListCreateView(APIView):
    def get(self, request, chat_id: int):
        user_id = request.user.id
        messages = Message.objects.filter(chat_id=chat_id, sender_id=user_id)
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

    def post(self, request, chat_id: int):
        user_id = request.user.id
        data = request.data.copy()
        data["sender"] = user_id
        data["chat"] = chat_id
        serializer = MessageSerializer(data=data)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Message sent successfully."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MessageUpdateDeleteView(APIView):
    def put(self, request, message_id: int):
        message = get_object_or_404(Message, id=message_id)
        serializer = MessageSerializer(message, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Message updated successfully."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, message_id: int):
        message = get_object_or_404(Message, id=message_id)
        message.delete()
        return Response({"message": "Message deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

