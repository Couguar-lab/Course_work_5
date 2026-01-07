# Трекер атомных привычек
![Django](https://img.shields.io/badge/Django-6.0-green)
![DRF](https://img.shields.io/badge/DRF-3.16-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue)
![Celery](https://img.shields.io/badge/Celery-5.6-red)
![Redis](https://img.shields.io/badge/Redis-7.1-red)
![Telegram](https://img.shields.io/badge/Telegram_Bot-API-blue)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

Бэкенд-сервис для трекера полезных привычек по книге Джеймса Клира **«Атомные привычки»**.

## Функционал

- Регистрация и авторизация по email (JWT)
- CRUD операций с привычками
- Валидация по правилам книги (время ≤120 сек, периодичность ≤7 дней и т.д.)
- Публичные привычки (доступны всем для просмотра)
- Напоминания о привычках в Telegram через Celery
- Привязка Telegram-аккаунта через deep linking
- Пагинация по 5 элементов
- Документация API в Swagger (/api/docs/)

## Технологии

- Django 6.0
- Django REST Framework
- PostgreSQL
- Celery + Redis
- Telegram Bot API (python-telegram-bot)
- JWT-аутентификация (djangorestframework-simplejwt)
- drf-spectacular (Swagger)

## Установка и запуск

1. Клонирование репозитория

```bash
git clone https://github.com/Couguar-lab/Course_work_5.git
cd habit_tracker
```

2. Создание виртуального окружения

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. Установка зависимостей

```bash
pip install -r requirements.txt
```

4. Создание файла .env из .env.example и его заполнение

5. Запуск Redis (скачать установщик, если необходимо - https://redis.io/download)

6. Применение миграций

```bash
python manage.py migrate
```

7. Создание суперпользователя

```bash
python manage.py createsuperuser
```

8. Запуск сервисов:

- Сервер:

```bash
python manage.py runserver
```

- Celery worker:

```bash
.venv\Scripts\celery.exe -A habit_tracker worker -l info
```

- Celery beat:

```bash
.venv\Scripts\celery.exe -A habit_tracker beat -l info
```

- Telegram-бот:

```bash
python telegram_bot.py
```

9. Открыть в браузере:
- http://127.0.0.1:8000/api/docs/ — Swagger-документация
- http://127.0.0.1:8000/admin/ — админка

## Тесты
Тесты реализованы с использованием pytest и pytest-django.

Общее покрытие кода тестами — 84%+ (отчёт в папке htmlcov/index.html).

Что тестируется:

- **Модели**:

    - Корректность создания кастомного пользователя (CustomUser)
    - Генерация и уникальность кода верификации Telegram

- **API-эндпоинты**:

    - Регистрация пользователя
    - Получение deep-link для привязки Telegram (с авторизацией)
    - Верификация Telegram-кода
    - CRUD привычек (с проверкой прав доступа)
    - Список публичных привычек (без авторизации)

- **Задачи Celery**:

  - Отправка напоминаний в Telegram
  - Обновление поля next_reminder после выполнения задачи


Запуск тестов и генерация отчёта:

```Bash
pytest --cov=. --cov-report=html --cov-report=term-missing
```

Отчёт доступен по пути `htmlcov/index.html`.

## Лицензия
Проект распространяется под лицензией **MIT**.

Разрешается свободное использование, модификация и распространение кода как в личных, так и в коммерческих целях при условии сохранения оригинального уведомления об авторских правах и лицензии.

[Текст лицензии MIT](https://opensource.org/licenses/MIT)