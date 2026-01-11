import requests
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from .models import Habit


@shared_task
def send_habit_reminders():
    """Отправка напоминаний о привычках в Telegram"""
    now = timezone.now()
    habits = Habit.objects.filter(next_reminder__lte=now)

    token = settings.TELEGRAM_BOT_TOKEN
    for habit in habits:
        if habit.user.telegram_chat_id:
            message = (
                f"⏰ Напоминание!\n\n"
                f"Привычка: {habit.action}\n"
                f"Место: {habit.place or 'не указано'}\n"
                f"Время: {habit.time}\n"
                f"Вознаграждение: {habit.reward or 'не указано'}"
            )
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            payload = {
                "chat_id": habit.user.telegram_chat_id,
                "text": message,
                "parse_mode": "HTML",
            }
            try:
                requests.post(url, data=payload, timeout=10)
            except Exception as e:
                print(f"Ошибка отправки напоминания пользователю {habit.user}: {e}")

        # Обновляем следующее напоминание
        habit.next_reminder = now + timezone.timedelta(days=habit.periodicity)
        habit.save(update_fields=["next_reminder"])
