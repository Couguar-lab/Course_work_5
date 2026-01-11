from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя"""

    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class TelegramLinkView(APIView):
    """Получение ссылки на бота для привязки Telegram"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        bot_token = settings.TELEGRAM_BOT_TOKEN

        if not bot_token:
            return Response({"error": "Бот не настроен"}, status=500)

        bot_username = settings.TELEGRAM_BOT_USERNAME
        deep_link = (
            f"https://t.me/{bot_username}?start={user.telegram_verification_code}"
        )

        return Response(
            {
                "message": "Перейдите по ссылке для привязки Telegram",
                "deep_link": deep_link,
                "code": str(
                    user.telegram_verification_code
                ),  # оставляем для теста, потом можно убрать
            }
        )


class TelegramVerifyView(APIView):
    """Верификация по коду из Telegram (вызывается ботом или вручную для теста)"""

    permission_classes = [AllowAny]

    def post(self, request):
        code = request.data.get("code")
        chat_id = request.data.get("chat_id")

        if not code or not chat_id:
            return Response(
                {"error": "code и chat_id обязательны"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = User.objects.get(
                telegram_verification_code=code, telegram_verification_used=False
            )
            user.telegram_chat_id = chat_id
            user.telegram_verification_used = True
            user.save()
            return Response({"message": "Telegram успешно привязан"})
        except User.DoesNotExist:
            return Response(
                {"error": "Неверный или использованный код"},
                status=status.HTTP_400_BAD_REQUEST,
            )
