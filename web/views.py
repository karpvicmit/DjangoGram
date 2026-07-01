from django.views import View
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from web.forms import UserForm, UserProfileForm, PostForm, PostTagFormSet, PostImageFormSet, PostImageForm, \
    PostTagForm, CommentForm, MessageForm, ChatForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from core.models import Profile, User, PostImage, Post, Comment, PostLike, CommentLike, Follow, Chat, Message
from django.core.files.storage import default_storage
from django.db.models.signals import post_delete
from django.db.models import Count, Exists, OuterRef
from django.dispatch import receiver

class RenderFormMixin:
    def render(self, request, form):
        return render(request, self.template, {'form': form})


# 3.1.1 Signup, Login, Logout

class SignupView(View, RenderFormMixin):
    template = 'signup.html'

    def get(self, request):
        return self.render(request, UserForm())

    def post(self, request):
        form = UserForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)
            return redirect('feed')
        else:
            messages.error(request, "Unsuccessful registration. Invalid information.")
        return self.render(request, form)

class LoginView(View, RenderFormMixin):
    template = 'login.html'

    def get(self, request):
        return self.render(request, AuthenticationForm())


    def post(self, request):
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            form.clean()
            user = form.get_user()
            if user is not None:
                login(request, user)
                messages.info(request, 'You have successfully logged in!')
                return redirect('feed')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")

        return self.render(request, form)


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('login')

# 3.1.2 Profile
class ProfileView(View):
    def get(self, request):
        profile = Profile.objects.get(user=request.user)
        form = UserProfileForm(
            instance=profile,
            initial={
                "username": request.user.username,
                "email": request.user.email,
            },
            readonly=True
        )
        context = {
            'profile': profile,
            'form': form,
        }
        return render(request, 'profile/profile.html', context)


class EditProfileView(View):
    def get(self, request):
        profile = Profile.objects.get(user=request.user)
        form = UserProfileForm(
            instance=profile,
            initial={
                "username": request.user.username,
                "email": request.user.email,
            }
        )
        context = {
            'profile': profile,
            'form': form,
        }
        return render(request, 'profile/edit_profile.html', context)

    def post(self, request):
        user_profile = Profile.objects.get(user=request.user)
        form = UserProfileForm(request.POST, request.FILES,
                               instance=user_profile,
                               initial={
                                    "username": request.user.username,
                                    "email": request.user.email,
                                })
        if form.is_valid():
            form.save()
            return redirect('profile')
        return render(request, 'profile/edit_profile.html', {'form': form})

class DeleteProfileView(View):
    def get(self, request):
        return render(request, 'profile/delete_profile.html')

    def post(self, request):
        user = request.user
        try:
            profile = Profile.objects.get(user=user)
            profile.delete()
        except Profile.DoesNotExist:
            messages.error(request, 'Profile not found.')

        user.delete()

        logout(request)

        messages.success(request, 'Your account and profile have been successfully deleted.')
        return redirect('login')


class UserProfileView(View):
    def get(self, request, user_id:int):
        user = get_object_or_404(User, id=user_id)
        is_follower = Follow.objects.filter(user_follower=request.user, user_following=user_id).exists()
        return render(request, 'profile/profile.html', {'user': user, 'is_follower': is_follower})


# 3.1.3 Feed
class FeedView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect("login")
        user_liked = PostLike.objects.filter(post=OuterRef('pk'), user=request.user)
        followings = request.user.following.all().values_list('user_following_id', flat=True)
        posts = (Post.objects
                    .filter(user__id__in=list(followings) + [request.user.id])
                    .order_by('-created_at')
                    .select_related('user')
                    .prefetch_related('post_image', 'post_tag')
                    .annotate(
                        likes_count=Count('postlike'),
                        user_like=Exists(user_liked)
                    )
                 )

        return render(request, 'feed.html', {'posts': posts})

# 3.1.4 Posts

class CreatePostView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect("login")
        post_form = PostForm()
        post_image_formset = PostImageFormSet()
        post_tag_formset = PostTagFormSet()
        context = {
            'post_form': post_form,
            'post_image_formset': post_image_formset,
            'post_tag_formset': post_tag_formset
        }
        return render(request, 'post/create_post.html', context)

    def post(self, request):
        post_form = PostForm(request.POST)
        post_image_formset = PostImageFormSet(request.POST, request.FILES)
        post_tag_formset = PostTagFormSet(request.POST)
        if post_form.is_valid() and post_image_formset.is_valid() and post_tag_formset.is_valid():
            new_post = post_form.save(commit=False)
            new_post.user = request.user
            new_post.save()

            for post_image in post_image_formset:
                if post_image.cleaned_data:
                    post_image = post_image.save(commit=False)
                    post_image.post = new_post
                    post_image.save()

            for post_tag in post_tag_formset:
                if post_tag.cleaned_data:
                    post_tag = post_tag.save(commit=False)
                    post_tag.post = new_post
                    post_tag.user = request.user
                    post_tag.save()

            return redirect('feed')

        context = {
            'post_form': post_form,
            'post_image_formset': post_image_formset,
            'post_tag_formset': post_tag_formset
        }

        return render(request, 'post/create_post.html', context)


class CreatePostImageForm(View):
    def get(self, request):
        return render(request, 'post/post_image_form.html', {'post_image_form': PostImageForm()})

class CreatePostTagForm(View):
    def get(self, request):
        return render(request, 'post/post_tag_form.html', {'post_tag_form': PostTagForm()})

class PostDetailView(View):
    def get(self, request, post_id:int):
        post = get_object_or_404(Post.objects.prefetch_related('post_image', 'post_tag'), id=post_id)
        return render(request, 'post/post_detail.html', {'post': post})

class EditPostView(View):
    def get(self, request, post_id:int):
        post = get_object_or_404(Post, id=post_id)
        post_form = PostForm(instance=post)
        post_image_formset = PostImageFormSet(instance=post)
        post_tag_formset = PostTagFormSet(instance=post)
        context = {
            'post_form': post_form,
            'post_image_formset': post_image_formset,
            'post_tag_formset': post_tag_formset
        }
        return render(request, 'post/edit_post.html', context)

    def post(self, request, post_id:int):
        post = get_object_or_404(Post, id=post_id)
        post_form = PostForm(request.POST,request.FILES, instance=post)
        post_image_formset = PostImageFormSet(request.POST, request.FILES, instance=post)
        post_tag_formset = PostTagFormSet(request.POST, instance=post)

        if post_form.is_valid() and post_image_formset.is_valid() and post_tag_formset.is_valid():
            post = post_form.save()
            post_image_formset.save()
            post_tag_formset.save()

            return redirect('post_detail', post_id=post.id)

        context = {
            'post_form': post_form,
            'post_image_formset': post_image_formset,
            'post_tag_formset': post_tag_formset
        }
        return render(request, 'post/edit_post.html', context)

class DeletePostView(View):
    def get(self, request, post_id:int):
        return render(request, 'post/delete_post.html')

    def post(self, request, post_id:int):
        post = get_object_or_404(Post, id=post_id)
        post.delete()
        return redirect('feed')

    @receiver(post_delete, sender=PostImage)
    def delete_post_image_file(sender, instance, **kwargs):
        if instance.image_url:
            default_storage.delete(instance.image_url.path)


# 3.1.5 Comments
class CommentFeedView(View):
    def get(self, request, post_id:int):
        user_liked = CommentLike.objects.filter(comment=OuterRef('pk'), user=request.user)
        comments = (Comment.objects
                    .filter(post=post_id)
                    .order_by('-created_at')
                    .prefetch_related('post', 'user')
                    .annotate(
                        likes_count=Count('commentlike'),
                        user_like=Exists(user_liked)
                    ))
        context = {
            'post_id': post_id,
            'comments': comments,
        }
        return render(request, '../templates/comment/comment_feed.html', context)


class CreateCommentView(View):
    def get(self, request, post_id:int):
        context = {
            'comment_form': CommentForm(),
            'post_id': post_id,
            'url': request.path
        }
        return render(request, 'comment/comment_form.html', context)

    def post(self, request, post_id:int):
        post = get_object_or_404(Post, id=post_id)
        comment_form = CommentForm(request.POST)

        if comment_form.is_valid():
            comment_form = comment_form.save(commit=False)
            comment_form.post = post
            comment_form.user = request.user
            comment_form.save()

        return JsonResponse({})

class EditCommentView(View):
    def get(self, request, post_id:int, comment_id:int):
        comment = get_object_or_404(Comment, id=comment_id)
        comment_form = CommentForm(instance=comment)
        context = {
            'comment_form': comment_form,
            'post_id': post_id,
            'url': request.path
        }
        return render(request, 'comment/comment_form.html', context)

    def post(self, request, post_id:int, comment_id:int):
        comment = get_object_or_404(Comment, id=comment_id)
        comment_form = CommentForm(request.POST, instance=comment)

        if comment_form.is_valid():
            comment_form.save()

        return JsonResponse({})

class DeleteCommentView(View):
    def get(self, request, post_id:int, comment_id:int):
        context = {
            'post_id': post_id,
            'comment_id': comment_id,
        }
        return render(request, 'comment/delete_comment.html', context)

    def post(self, request, post_id:int, comment_id:int):
        comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)
        comment.delete()
        return redirect('comments', post_id=post_id )

# 3.1.7 Likes
class CreateLikePostView(View):
    def post(self, request, post_id:int):
        PostLike.objects.create(user_id=request.user.id, post_id=post_id)
        likes_count = PostLike.objects.filter(post_id=post_id).count()
        return JsonResponse({'likes_count': likes_count})

class DeleteLikePostView(View):
    def post(self, request, post_id:int):
        post_like = get_object_or_404(PostLike, post_id=post_id, user_id=request.user.id)
        post_like.delete()
        likes_count = PostLike.objects.filter(post_id=post_id).count()
        return JsonResponse({'likes_count': likes_count})

class CreateLikeCommentView(View):
    def post(self, request, comment_id:int):
        CommentLike.objects.create(comment_id=comment_id, user_id=request.user.id)
        likes_count = CommentLike.objects.filter(comment_id=comment_id).count()
        return JsonResponse({'likes_count': likes_count})

class DeleteLikeCommentView(View):
    def post(self, request, comment_id:int):
        comment_like = get_object_or_404(CommentLike, comment_id=comment_id, user_id=request.user.id)
        comment_like.delete()
        likes_count = CommentLike.objects.filter(comment_id=comment_id).count()
        return JsonResponse({'likes_count': likes_count})

# 3.1.8 Follow
class CreateFollowingView(View):
    def post(self, request, following_id:int):
        user_following = get_object_or_404(User, id=following_id)
        if request.user == user_following:
            return JsonResponse({'error': "You can't subscribe to yourself."}, status=400)

        follow, created = Follow.objects.get_or_create(user_follower=request.user, user_following=user_following)
        if created:
            return JsonResponse({'message': 'Subscription completed!'})
        return JsonResponse({'message': 'You are already subscribed.'})


class DeleteFollowingView(View):
    def post(self, request, following_id:int):
        user_following = get_object_or_404(User, id=following_id)
        follow = Follow.objects.filter(user_follower=request.user, user_following=user_following)
        if follow.exists():
            follow.delete()
            return JsonResponse({'message': 'Subscription removed.'})
        return JsonResponse({'error': 'You are not subscribed to this user.'}, status=400)

class FollowingsView(View):
    def get(self, request):
        followings = User.objects.filter(followers__user_follower=request.user)
        context = {
            'title': f'Followings of {request.user.username}',
            'users': followings,
        }
        return render(request, 'follow/user_list.html', context)

class FollowersView(View):
    def get(self, request):
        followers = User.objects.filter(following__user_following=request.user)
        context = {
            'title': f'Followers of {request.user.username}',
            'users': followers,
        }
        return render(request, 'follow/user_list.html', context)

# 3.1.9 Chats
class ChatsView(LoginRequiredMixin, View):
    def get(self, request):
        chats = Chat.objects.filter(members=request.user)
        return render(request, 'chat/chats.html', {'chats': chats})

class CreateChatView(LoginRequiredMixin, View):
    def get(self, request):
        form = ChatForm()
        return render(request, 'chat/chat_form.html', {'form': form})

    def post(self, request):
        form = ChatForm(request.POST, request.FILES)
        if form.is_valid():
            chat = form.save(commit=False)
            members = form.cleaned_data['members']
            form.save()
            chat.members.set(members | User.objects.filter(id=request.user.id))

            return redirect('chats')
        return render(request, 'chat/chat_form.html', {'form': form})

class ChatDetailView(LoginRequiredMixin, View):
    def get(self, request, chat_id:int):
        chat = get_object_or_404(Chat, id=chat_id, members=request.user)
        messages = Message.objects.filter(chat=chat).order_by('created_at')
        form = MessageForm()
        return render(request, 'chat/chat_detail.html', {'chat': chat, 'messages': messages, 'form': form})

class EditChatView(LoginRequiredMixin, View):
    def get(self, request, chat_id):
        chat = get_object_or_404(Chat, id=chat_id, members=request.user)
        form = ChatForm(instance=chat)
        return render(request, 'chat/chat_form.html', {'form': form, 'chat': chat})

    def post(self, request, chat_id):
        chat = get_object_or_404(Chat, id=chat_id, members=request.user)
        form = ChatForm(request.POST, request.FILES, instance=chat)
        if form.is_valid():
            form.save()
            return redirect('chats')
        return render(request, 'chat/chat_form.html', {'form': form, 'chat': chat})

class DeleteChatView(LoginRequiredMixin, View):
    def get(self, request, chat_id):
        chat = get_object_or_404(Chat, id=chat_id, members=request.user)
        return render(request, 'chat/chat_delete.html', {'chat': chat})

    def post(self, request, chat_id):
        chat = get_object_or_404(Chat, id=chat_id, members=request.user)
        chat.delete()
        return redirect('chats')

# 3.1.10 Messages
class CreateMessageView(LoginRequiredMixin, View):
    def post(self, request, chat_id):
        chat = get_object_or_404(Chat, id=chat_id, members=request.user)
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.chat = chat
            message.sender = request.user
            message.save()
            message.recipients.set(chat.members.exclude(id=request.user.id))
            return redirect('chat_detail', chat_id=chat.id)
        return render(request, 'chat/chat_detail.html', {'chat': chat, 'form': form})


class EditMessageView(LoginRequiredMixin, View):
    def get(self, request, message_id):
        message = get_object_or_404(Message, id=message_id, sender=request.user)
        form = MessageForm(instance=message)
        return render(request, 'chat/message_form.html', {'form': form, 'message': message})

    def post(self, request, message_id):
        message = get_object_or_404(Message, id=message_id, sender=request.user)
        form = MessageForm(request.POST, instance=message)
        if form.is_valid():
            form.save()
            return redirect('chat_detail', chat_id=message.chat.id)
        return render(request, 'chat/message_form.html', {'form': form, 'message': message})


class DeleteMessageView(LoginRequiredMixin, View):
    def get(self, request, message_id):
        message = get_object_or_404(Message, id=message_id, sender=request.user)
        return render(request, 'chat/message_delete.html', {'message': message})

    def post(self, request, message_id):
        message = get_object_or_404(Message, id=message_id, sender=request.user)
        chat_id = message.chat.id
        message.delete()
        return redirect('chat_detail', chat_id=chat_id)
