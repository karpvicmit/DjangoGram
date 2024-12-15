from rest_framework.views import APIView
from django.http import JsonResponse


class RootAPI(APIView):
    def get(self, request):
        return JsonResponse({
            "message": "Welcome to DjangoGramm API v1",
            "version": "v1",
        })

# 3.2.1 Реєстрація та аутентифікація
class SignupAPI(APIView):
    def post(self, request):
        return JsonResponse({})  # Реєстрація користувача

class LoginAPI(APIView):
    def post(self, request):
        return JsonResponse({})  # Аутентифікація користувача

class LogoutAPI(APIView):
    def post(self, request):
        return JsonResponse({})  # Деаутентифікація користувача

# 3.2.2 Профіль користувача
class UserProfileAPI(APIView):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Отримання профілю користувача

    def post(self, request, user_id:int):
        return JsonResponse({})  # Створення профілю користувача

    def put(self, request, user_id:int):
        return JsonResponse({})  # Редагування профілю користувача

    def delete(self, request, user_id:int):
        return JsonResponse({})  # Видалення профілю користувача

# 3.2.4 Пости
class UserPostsAPI(APIView):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Отримання всіх постів користувача

    def post(self, request, user_id:int):
        return JsonResponse({})  # Створення нового поста

class PostDetailAPI(APIView):
    def put(self, request, user_id:int, post_id:int):
        return JsonResponse({})  # Редагування поста

    def delete(self, request, user_id:int, post_id:int):
        return JsonResponse({})  # Видалення поста

# 3.2.5 Коментарі
class PostCommentsAPI(APIView):
    def get(self, request, post_id:int):
        return JsonResponse({})  # Отримання всіх коментарів до поста

    def post(self, request, post_id:int):
        return JsonResponse({})  # Додавання коментаря до поста

class CommentDetailAPI(APIView):
    def put(self, request, post_id:int, comment_id:int):
        return JsonResponse({})  # Редагування коментаря

    def delete(self, request, post_id:int, comment_id:int):
        return JsonResponse({})  # Видалення коментаря

# 3.2.6 Теги
class PostTagsAPI(APIView):
    def get(self, request, user_id:int, post_id:int):
        return JsonResponse({})  # Отримання всіх тегів до поста

    def post(self, request, user_id:int, post_id:int):
        return JsonResponse({})  # Додавання тега до поста

class TagDetailAPI(APIView):
    def put(self, request, user_id:int, post_id:int, tag_id:int):
        return JsonResponse({})  # Редагування тега до поста

    def delete(self, request, user_id:int, post_id:int, tag_id:int):
        return JsonResponse({})  # Видалення тега до поста

class CommentTagsAPI(APIView):
    def get(self, request, user_id:int, comment_id:int):
        return JsonResponse({})  # Отримання всіх тегів до коментаря

    def post(self, request, user_id:int, comment_id:int):
        return JsonResponse({})  # Додавання тега до коментаря

class CommentTagDetailAPI(APIView):
    def put(self, request, user_id:int, comment_id:int, tag_id:int):
        return JsonResponse({})  # Редагування тега до коментаря

    def delete(self, request, user_id:int, comment_id:int, tag_id:int):
        return JsonResponse({})  # Видалення тега до коментаря

# 3.2.7 Лайки (Діслайки)
class PostLikeAPI(APIView):
    def get(self, request, user_id:int, post_id:int, value:int):
        value = bool(value)
        return JsonResponse({})  # Отримання всіх лайків (діслайків) до поста

    def post(self, request, user_id:int, post_id:int, value:int):
        value = bool(value)
        return JsonResponse({})  # Додавання лайка (діслайка) до поста

    def delete(self, request, user_id:int, post_id:int):
        return JsonResponse({})  # Видалення лайка (діслайка) до поста

class CommentLikeAPI(APIView):
    def get(self, request, user_id:int, comment_id:int, value:int):
        value = bool(value)
        return JsonResponse({})  # Отримання всіх лайків (діслайків) до коментаря

    def post(self, request, user_id:int, comment_id:int, value:int):
        value = bool(value)
        return JsonResponse({})  # Додавання лайка (діслайка) до коментаря

    def delete(self, request, user_id:int, comment_id:int):
        return JsonResponse({})  # Видалення лайка (діслайка) до коментаря

# 3.2.8 Підписка
class UserFollowingAPI(APIView):
    def post(self, request, user_id:int, following_id:int):
        return JsonResponse({})  # Створення підписки

    def delete(self, request, user_id:int, following_id:int):
        return JsonResponse({})  # Видалення підписки

class FollowingsAPI(APIView):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Отримання всіх підписок користувача

class FollowersAPI(APIView):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Отримання всіх підписників користувача

# 3.2.9 Повідомлення
class InboxMessagesAPI(APIView):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Отримання вхідних повідомлень користувача

class SentMessagesAPI(APIView):
    def get(self, request, user_id:int):
        return JsonResponse({})  # Отримання надісланих повідомлень користувача

class MessageAPI(APIView):
    def post(self, request, user_id:int):
        return JsonResponse({})  # Створення повідомлення користувача

class MessageDetailAPI(APIView):
    def put(self, request, user_id:int, message_id:int):
        return JsonResponse({})  # Редагування повідомлення користувача

    def delete(self, request, user_id:int, message_id:int):
        return JsonResponse({})  # Видалення повідомлення користувача
