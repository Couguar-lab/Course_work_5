import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "habit_tracker.settings")

app = Celery("habit_tracker")

app.config_from_object("django.conf:settings", namespace="CELERY")

app.autodiscover_tasks()

# Beat schedule — проверка напоминаний каждые 5 минут (для теста)
app.conf.beat_schedule = {
    "check-habit-reminders-every-5-minutes": {
        "task": "habits.tasks.send_habit_reminders",
        "schedule": crontab(minute="*/5"),
    },
}
