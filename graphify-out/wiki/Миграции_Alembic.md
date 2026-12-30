# Миграции Alembic

> 59 nodes

## Key Concepts

- **sqlalchemy** (38 connections)
- **alembic** (17 connections)
- **env.py** (10 connections) — `bot/migrations/env.py`
- **20260303_initial.py** (5 connections) — `bot/migrations/versions/20260303_initial.py`
- **20261005_progress.py** (5 connections) — `bot/migrations/versions/20261005_progress.py`
- **20260609_add_user_notifications.py** (4 connections) — `bot/migrations/versions/20260609_add_user_notifications.py`
- **20260609_add_users.py** (4 connections) — `bot/migrations/versions/20260609_add_users.py`
- **20260907_rename_zoom_link.py** (4 connections) — `bot/migrations/versions/20260907_rename_zoom_link.py`
- **20260930_deadlines.py** (4 connections) — `bot/migrations/versions/20260930_deadlines.py`
- **20261003_user_news.py** (4 connections) — `bot/migrations/versions/20261003_user_news.py`
- **20261004_news_default_on.py** (4 connections) — `bot/migrations/versions/20261004_news_default_on.py`
- **20261006_magolego.py** (4 connections) — `bot/migrations/versions/20261006_magolego.py`
- **20261007_feedback.py** (4 connections) — `bot/migrations/versions/20261007_feedback.py`
- **20261008_thanks_count.py** (4 connections) — `bot/migrations/versions/20261008_thanks_count.py`
- **20261009_notify_on.py** (4 connections) — `bot/migrations/versions/20261009_notify_on.py`
- **20261010_view_module.py** (4 connections) — `bot/migrations/versions/20261010_view_module.py`
- **20261011_deadline_note.py** (4 connections) — `bot/migrations/versions/20261011_deadline_note.py`
- **get_url()** (3 connections) — `bot/migrations/env.py`
- **run_migrations_offline()** (3 connections) — `bot/migrations/env.py`
- **run_migrations_online()** (3 connections) — `bot/migrations/env.py`
- **20261001_deadline_exam.py** (3 connections) — `bot/migrations/versions/20261001_deadline_exam.py`
- **20261002_deadline_milestone.py** (3 connections) — `bot/migrations/versions/20261002_deadline_milestone.py`
- **upgrade()** (2 connections) — `bot/migrations/versions/20260303_initial.py`
- **upgrade()** (2 connections) — `bot/migrations/versions/20260609_add_user_notifications.py`
- **upgrade()** (2 connections) — `bot/migrations/versions/20260609_add_users.py`
- *... and 34 more nodes in this community*

## Relationships

- [Модели БД и импорт расписания](Модели_БД_и_импорт_расписания.md) (5 shared connections)
- [Объявления (announce)](Объявления_announce.md) (1 shared connections)
- [Тесты подключения](Тесты_подключения.md) (1 shared connections)
- [Обратная связь: обработчики](Обратная_связь-_обработчики.md) (1 shared connections)
- [Выбор предметов (маголего): логика](Выбор_предметов_маголего-_логика.md) (1 shared connections)
- [Импорт из Google Sheet и отметки](Импорт_из_Google_Sheet_и_отметки.md) (1 shared connections)

## Source Files

- `bot/migrations/env.py`
- `bot/migrations/versions/20260303_initial.py`
- `bot/migrations/versions/20260609_add_user_notifications.py`
- `bot/migrations/versions/20260609_add_users.py`
- `bot/migrations/versions/20260907_rename_zoom_link.py`
- `bot/migrations/versions/20260930_deadlines.py`
- `bot/migrations/versions/20261001_deadline_exam.py`
- `bot/migrations/versions/20261002_deadline_milestone.py`
- `bot/migrations/versions/20261003_user_news.py`
- `bot/migrations/versions/20261004_news_default_on.py`
- `bot/migrations/versions/20261005_progress.py`
- `bot/migrations/versions/20261006_magolego.py`
- `bot/migrations/versions/20261007_feedback.py`
- `bot/migrations/versions/20261008_thanks_count.py`
- `bot/migrations/versions/20261009_notify_on.py`
- `bot/migrations/versions/20261010_view_module.py`
- `bot/migrations/versions/20261011_deadline_note.py`

## Audit Trail

- EXTRACTED: 102 (100%)
- INFERRED: 0 (0%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*