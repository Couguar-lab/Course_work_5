from django.urls import path

from .views import RegisterView, TelegramLinkView, TelegramVerifyView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("telegram/link/", TelegramLinkView.as_view(), name="telegram-link"),
    path("telegram/verify/", TelegramVerifyView.as_view(), name="telegram-verify"),
]
