from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils import timezone

from users.models import CustomUser


class Habit(models.Model):
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=255, blank=True, verbose_name="Место")
    time = models.TimeField(verbose_name="Время")
    action = models.CharField(max_length=255, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=False, verbose_name="Признак приятной привычки"
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_to",
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        validators=[MaxValueValidator(7)],
        verbose_name="Периодичность (в днях)",
    )
    reward = models.CharField(max_length=255, blank=True, verbose_name="Вознаграждение")
    execution_time = models.PositiveSmallIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name="Время на выполнение (секунды)",
    )
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")
    next_reminder = models.DateTimeField(
        null=True, blank=True, verbose_name="Следующее напоминание"
    )

    def clean(self):
        """Валидация по правилам из книги Джеймса Клира"""
        super().clean()

        # 1. Исключить одновременный выбор связанной привычки и вознаграждения
        if self.related_habit and self.reward:
            raise ValidationError(
                "Нельзя указывать одновременно связанную привычку и вознаграждение."
            )

        # 2. В связанные привычки могут попадать только приятные привычки
        if self.related_habit and not self.related_habit.is_pleasant:
            raise ValidationError("Связанная привычка должна иметь признак приятной.")

        # 3. У приятной привычки не может быть вознаграждения или связанной привычки
        if self.is_pleasant and (self.reward or self.related_habit):
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )

        # 4. Периодичность не реже 1 раза в 7 дней
        if self.periodicity > 7:
            raise ValidationError("Периодичность не может быть реже 1 раза в 7 дней.")

    def save(self, *args, **kwargs):
        # Если это новое создание — устанавливаем первое напоминание
        if not self.pk and not self.next_reminder:
            self.next_reminder = timezone.now() + timezone.timedelta(
                days=self.periodicity
            )
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.action} в {self.time} — {self.user}"

    class Meta:
        verbose_name = "привычка"
        verbose_name_plural = "привычки"
        ordering = ["-id"]
        unique_together = []  # если нужно добавить уникальность
