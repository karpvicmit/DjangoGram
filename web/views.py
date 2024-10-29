from django.views import View
from django.conf import settings
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.urls import reverse_lazy
from django.contrib.auth import login, authenticate, logout
from core.forms import CustomUserCreationForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from core.models import User



# 3.1.1 Реєстрація та аутентифікація

serializer = URLSafeTimedSerializer(settings.SECRET_KEY)

def send_confirmation_email(user):
    token = serializer.dumps(user.email, salt='email-confirmation-salt')
    confirm_url = f"{settings.SITE_URL}{reverse_lazy('confirm_email', args=[token])}"
    message = f'Follow the link to confirm your registration: {confirm_url}'
    send_mail(
        'Confirmation of registration',
        message,
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False,
    )

class SignupView(View):
    def get(self, request):
        form = CustomUserCreationForm()
        return render(request, 'signup.html', {'form': form})

    def post(self, request):
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.save()

            # send_confirmation_email(user)
            # messages.success(request, "Please confirm your email address to complete your registration.")

            login(request, user)
            return redirect('feed')
        else:
            messages.error(request, "Unsuccessful registration. Invalid information.")
        return render(request, 'signup.html', {'form': form})


class ConfirmEmailView(View):
    def get(self, request, token):
        try:
            email = serializer.loads(token, salt='email-confirmation-salt', max_age=3600) # токен працює лише одну годину
        except SignatureExpired:
            messages.error(request, "The verification link has expired. Try registering again.")
            return redirect('signup')
        except BadSignature:
            return HttpResponseBadRequest("Invalid token")

        user = User.objects.filter(email=email).first()
        if user:
            user.is_confirmed = True
            user.is_active = True
            user.save()
            messages.success(request, "Your email has been successfully confirmed!")
            return redirect('login')
        else:
            return HttpResponseBadRequest("User not found")


class LoginView(View):
    def get(self, request):
        form = AuthenticationForm()
        return render(request, 'login.html', {'form': form})

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('feed')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")

        return render(request, 'login.html', {'form': form})


class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('login')


# 3.1.2 Профіль користувача
class ProfileView(View):
    def get(self, request):
        return JsonResponse({})  # Відображення профілю дійсного користувача

    def post(self, request):
        return JsonResponse({})  # Обробка даних форми створення профілю

    def delete(self, request):
        return JsonResponse({})  # Видалення профілю


class EditProfileView(View):
    def get(self, request):
        return JsonResponse({})  # Форма редагування профілю

    def post(self, request):
        return JsonResponse({})  # Обробка даних форми редагування профілю


class UserProfileView(View):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Відображення профілю заданого користувача


# 3.1.3 Стрічка
class FeedView(View):
    def get(self, request):
        return JsonResponse({})  # Перегляд всіх постів дійсного користувача


# 3.1.4 Пости
class PostView(View):
    def get(self, request):
        return JsonResponse({})  # Перегляд власних постів дійсного користувача

    def post(self, request):
        return JsonResponse({})  # Обробка даних форми створення нового поста


class EditPostView(View):
    def get(self, request, post_id:int):
        return JsonResponse({})  # Форма редагування поста

    def post(self, request, post_id:int):
        return JsonResponse({})  # Обробка даних форми редагування поста

    def delete(self, request, post_id:int):
        return JsonResponse({})  # Видалення поста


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