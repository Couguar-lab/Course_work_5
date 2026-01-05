import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from habits.models import Habit
from habits.tasks import send_habit_reminders
from users.models import CustomUser


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def authenticated_client(api_client):
    user = CustomUser.objects.create_user(username="authuser", password="pass123")
    api_client.force_authenticate(user=user)
    return api_client, user


@pytest.fixture
def user():
    return CustomUser.objects.create_user(username="regularuser", password="pass123")


@pytest.mark.django_db
def test_habit_model_validation(user):
    # Valid
    habit = Habit(
        user=user, action="Test", time="12:00:00", execution_time=60, periodicity=1
    )
    habit.full_clean()
    habit.save()
    assert habit.action == "Test"

    # Invalid: execution_time >120
    with pytest.raises(ValidationError):
        invalid_habit = Habit(
            user=user,
            action="Invalid",
            time="12:00:00",
            execution_time=121,
            periodicity=1,
        )
        invalid_habit.full_clean()

    # Invalid: reward and related_habit together
    pleasant_habit = Habit(
        user=user,
        action="Pleasant",
        time="12:00:00",
        execution_time=60,
        periodicity=1,
        is_pleasant=True,
    )
    pleasant_habit.save()
    with pytest.raises(ValidationError):
        invalid = Habit(
            user=user,
            action="Invalid",
            time="12:00:00",
            execution_time=60,
            periodicity=1,
            reward="reward",
            related_habit=pleasant_habit,
        )
        invalid.full_clean()

    # Invalid: periodicity >7
    with pytest.raises(ValidationError):
        invalid = Habit(
            user=user,
            action="Invalid",
            time="12:00:00",
            execution_time=60,
            periodicity=8,
        )
        invalid.full_clean()


@pytest.mark.django_db
def test_habit_api_crud(authenticated_client):
    client, user = authenticated_client
    url = reverse("habit-list")
    data = {
        "action": "New Habit",
        "time": "12:00:00",
        "execution_time": 60,
        "periodicity": 1,
    }
    response = client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED

    habit_id = response.data["id"]
    detail_url = reverse("habit-detail", args=[habit_id])
    response = client.get(detail_url)
    assert response.status_code == status.HTTP_200_OK

    response = client.delete(detail_url)
    assert response.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
def test_public_habits_api(api_client):
    user = CustomUser.objects.create_user(username="publicuser", password="pass123")
    Habit.objects.create(
        user=user,
        action="Public",
        time="12:00:00",
        execution_time=60,
        periodicity=1,
        is_public=True,
    )
    url = reverse("public-habits")
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK
    assert "results" in response.data
    assert len(response.data["results"]) == 1


@pytest.mark.django_db
def test_reminders_task():
    user = CustomUser.objects.create_user(
        username="taskuser", password="pass123", telegram_chat_id="123456789"
    )
    past_time = timezone.now() - timezone.timedelta(minutes=1)
    habit = Habit.objects.create(
        user=user,
        action="Remind",
        time="12:00:00",
        execution_time=60,
        periodicity=1,
        next_reminder=past_time,
    )
    old_reminder = habit.next_reminder
    send_habit_reminders()
    habit.refresh_from_db()
    assert habit.next_reminder > old_reminder
