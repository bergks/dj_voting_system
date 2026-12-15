# Система голосования
Django-проект для голосований о фильмах. Создавать, редактировать и удалять голосования и кандидатов, а также завершать голосования можно без входа.

Учебный проект по дисциплине «Технологии разработки приложений на базе фреймворков».

## Стек
- Python 3.14
- Django 5.2
- SQLite
- django-debug-toolbar 8.0.0 (dev)
- Pillow 12.3.0

## Структура проекта

1. candidates - Кандидаты и категории - Category, Candidate
2. user - Пользователи - User
3. votes - Голосования и голоса - Poll, Vote
4. pages - Главная, 404 и общие страницы

## Установка и запуск

Из корня репозитория в PowerShell выполните команды.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe voting_system\manage.py migrate
.\venv\Scripts\python.exe voting_system\manage.py createsuperuser
.\venv\Scripts\python.exe voting_system\manage.py runserver
```

## Основные страницы

/ — главная (топ-голосование по числу голосов)

/votes/ — список голосований (поиск по вопросу, фильтр по статусу, сортировка)

/votes/<id>/ — карточка голосования с вариантами, результатами и кнопками управления

/votes/<id>/delete/ — подтверждение удаления голосования и связанных голосов

/votes/statistics/ — статистика голосований

/candidates/ — список кандидатов (поиск, фильтры по категории и году)

/candidates/<id> — карточка кандидата с постером, если он загружен

/candidates/<id>/delete/ — подтверждение удаления кандидата, его вариантов в голосованиях и голосов за него

/admin/ — админка Django

404 — кастомная страница pages/404.html
