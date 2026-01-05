import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Кастомная модель пользователя с поддержкой Telegram"""

    telegram_chat_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        unique=True,
        verbose_name="Telegram Chat ID",
        help_text="ID чата из Telegram после привязки",
    )
    telegram_verification_code = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        verbose_name="Код верификации для Telegram",
        help_text="Одноразовый код для привязки аккаунта",
    )
    telegram_verification_used = models.BooleanField(
        default=False,
        verbose_name="Код уже использован",
    )

    def __str__(self) -> str:
        return self.username

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
        ordering = ["username"]
