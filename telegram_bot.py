import logging
import os

import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# === НАСТРОЙКА DJANGO ДЛЯ ОТДЕЛЬНОГО СКРИПТА ===
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "habit_tracker.settings")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    chat_id = update.effective_chat.id

    if not args:
        await update.message.reply_text(
            "Привет! 👋\n\n"
            "Чтобы привязать этот чат к твоему аккаунту в приложении, "
            "используй команду:\n/start <код_из_приложения>"
        )
        return

    code = args[0]

    # Вызываем API верификации
    api_url = "http://127.0.0.1:8000/api/telegram/verify/"  # В проде заменить на реальный домен
    payload = {"code": code, "chat_id": str(chat_id)}

    try:
        response = requests.post(api_url, json=payload, timeout=10)
        if response.status_code == 200:
            await update.message.reply_text(
                "✅ Аккаунт успешно привязан!\nТеперь ты будешь получать напоминания о привычках ⏰"
            )
        else:
            data = response.json()
            error_msg = data.get("error", "Неизвестная ошибка")
            await update.message.reply_text(f"❌ Ошибка привязки:\n{error_msg}")
    except requests.exceptions.ConnectionError:
        await update.message.reply_text(
            "❌ Не удалось подключиться к серверу. Убедись, что бэкенд запущен."
        )
    except Exception as e:
        logging.error(f"Ошибка при верификации: {e}")
        await update.message.reply_text("❌ Произошла ошибка. Попробуй позже.")


if __name__ == "__main__":
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN не найден в настройках. Проверь .env")

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))

    print("🤖 Telegram-бот запущен и работает...")
    print("Для остановки нажми Ctrl+C")
    app.run_polling()
