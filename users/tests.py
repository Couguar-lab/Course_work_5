import uuid

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from users.models import CustomUser

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_custom_user_creation():
    user = User.objects.create_user(username="test", password="pass123")
    assert user.username == "test"
    assert user.telegram_chat_id is None
    assert isinstance(user.telegram_verification_code, uuid.UUID)
    assert user.telegram_verification_used is False


@pytest.mark.django_db
def test_register_api():
    client = APIClient()
    url = reverse("register")
    data = {
        "username": "newuser",
        "email": "new@ex.com",
        "password": "strongpass123",
        "password_confirm": "strongpass123",
    }
    response = client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED
    user = User.objects.get(username="newuser")
    assert user.email == "new@ex.com"


@pytest.mark.django_db
def test_telegram_link_api(api_client):
    user = CustomUser.objects.create_user(username="linkuser", password="pass123")
    api_client.force_authenticate(user=user)
    url = reverse("telegram-link")
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK
    assert "deep_link" in response.data
    assert "code" in response.data


@pytest.mark.django_db
def test_telegram_verify_api():
    user = User.objects.create_user(username="verifyuser", password="pass")
    code = str(user.telegram_verification_code)
    url = reverse("telegram-verify")
    data = {"code": code, "chat_id": "123456789"}
    client = APIClient()
    response = client.post(url, data)
    assert response.status_code == status.HTTP_200_OK
    user.refresh_from_db()
    assert user.telegram_chat_id == "123456789"
    assert user.telegram_verification_used is True
