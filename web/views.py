from django.views import View
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout

from core.forms import UserForm, UserProfileForm, PostForm, PostTagFormSet, PostImageFormSet, PostImageForm, PostTagForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from core.models import Profile, User, PostImage, Post
from django.core.files.storage import default_storage
from django.db.models.signals import post_delete
from django.dispatch import receiver

# 3.1.1 Реєстрація та аутентифікація

class SignupView(View):
    def get(self, request):
        form = UserForm()
        return render(request, 'registration/signup.html', {'form': form})

    def post(self, request):
        form = UserForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.save()
            login(request, user)
            return redirect('feed')
        else:
            messages.error(request, "Unsuccessful registration. Invalid information.")
        return render(request, 'registration/signup.html', {'form': form})

class LoginView(View):
    def get(self, request):
        form = AuthenticationForm()
        return render(request, 'registration/login.html', {'form': form})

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

        return render(request, 'registration/login.html', {'form': form})


class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('login')

# 3.1.2 Профіль користувача
class ProfileView(View):
    def get(self, request):
        return render(request, 'profile/profile.html', {'user': request.user})


class EditProfileView(View):
    def get(self, request):
        user_profile, created = Profile.objects.get_or_create(user=request.user)
        form = UserProfileForm(instance=user_profile)
        return render(request, 'profile/edit_profile.html', {'form': form})

    def post(self, request):
        user_profile, created = Profile.objects.get_or_create(user=request.user)
        form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            return redirect('edit_profile')

    def delete(self, request):
        return JsonResponse({})  # Видалення профілю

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
        return render(request, 'profile/profile.html', {'user': user})


# 3.1.3 Стрічка
class FeedView(View):
    def get(self, request):
        posts = (Post.objects
                 .filter(user = request.user)
                 .order_by('-created_at')
                 .select_related('user')
                 .prefetch_related('post_image', 'post_tag'))
        return render(request, 'feed.html', {'posts': posts})


# 3.1.4 Пости

class CreatePostView(View):
    def get(self, request):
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
            post_tags = post_tag_formset.save(commit=False)
            for post_tag in post_tags:
                post_tag.user = request.user
                post_tag.save()

        return redirect('post_detail', post_id=post.id)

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


# 3.1.5 Коментарі
class CommentView(View):
    def get(self, request, post_id:int):
        return JsonResponse({})  # Форма створення нового коментаря

    def post(self, request, post_id:int):
        return JsonResponse({})  # Обробка даних форми створення коментаря


class EditCommentView(View):
    def get(self, request, post_id:int, comment_id:int):
        return JsonResponse({})  # Форма редагування коментаря

    def post(self, request, post_id:int, comment_id:int):
        return JsonResponse({})  # Обробка даних форми редагування коментаря

    def delete(self, request, post_id:int, comment_id:int):
        return JsonResponse({})  # Видалення коментаря


# 3.1.6 Теги
class TagPostView(View):
    def get(self, request, post_id:int):
        return JsonResponse({})  # Форма створення нового тега до поста

    def post(self, request, post_id:int):
        return JsonResponse({})  # Обробка даних форми створення нового тега


class EditTagPostView(View):
    def get(self, request, post_id:int, tag_id:int):
        return JsonResponse({})  # Форма редагування тега

    def post(self, request, post_id:int, tag_id:int):
        return JsonResponse({})  # Обробка даних форми редагування тега

    def delete(self, request, post_id:int, tag_id:int):
        return JsonResponse({})  # Видалення тега


class TagCommentView(View):
    def get(self, request, comment_id:int):
        return JsonResponse({})  # Форма створення нового тега до коментаря

    def post(self, request, comment_id:int):
        return JsonResponse({})  # Обробка даних форми створення нового тега


class EditTagCommentView(View):
    def get(self, request, comment_id:int, tag_id:int):
        return JsonResponse({})  # Форма редагування тега до коментаря

    def post(self, request, comment_id:int, tag_id:int):
        return JsonResponse({})  # Обробка даних форми редагування тега до коментаря

    def delete(self, request, comment_id:int, tag_id:int):
        return JsonResponse({})  # Видалення тега до коментаря


# 3.1.7 Лайки (Діслайки)
class LikePostView(View):
    def post(self, request, post_id:int, value:int):
        value = bool(value)
        return JsonResponse({})  # Додавання лайка/діслайка до поста

    def delete(self, request, post_id:int):
        return JsonResponse({})  # Видалення лайка/діслайка до поста


class LikeCommentView(View):
    def post(self, request, comment_id:int, value:int):
        value = bool(value)
        return JsonResponse({})  # Додавання лайка/діслайка до коментаря

    def delete(self, request, comment_id:int):
        return JsonResponse({})  # Видалення лайка/діслайка до коментаря


# 3.1.8 Підписка
class FollowingView(View):
    def post(self, request, following_id:int):
        return JsonResponse({})  # Створення підписки

    def delete(self, request, following_id:int):
        return JsonResponse({})  # Видалення підписки

    def get(self, request):
        return JsonResponse({})  # Перегляд підписок та підписників


# 3.1.9 Повідомлення
class InboxMessagesView(View):
    def get(self, request):
        return JsonResponse({})  # Перегляд вхідних повідомлень


class SentMessagesView(View):
    def get(self, request):
        return JsonResponse({})  # Перегляд надісланих повідомлень


class MessageView(View):
    def get(self, request):
        return JsonResponse({})  # Форма створення нового повідомлення

    def post(self, request):
        return JsonResponse({})  # Обробка даних форми створення нового повідомлення


class EditMessageView(View):
    def get(self, request, message_id:int):
        return JsonResponse({})  # Форма редагування повідомлення

    def post(self, request, message_id:int):
        return JsonResponse({})  # Обробка даних форми редагування повідомлення

    def delete(self, request, message_id:int):
        return JsonResponse({})  # Видалення повідомлення
