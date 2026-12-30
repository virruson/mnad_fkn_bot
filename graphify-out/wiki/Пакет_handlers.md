# Пакет handlers

> 10 nodes

## Key Concepts

- **auth.py** (27 connections) — `bot/handlers/auth.py`
- **commands.py** (23 connections) — `bot/handlers/commands.py`
- **ui.py** (16 connections) — `bot/utils/ui.py`
- **telegram** (14 connections)
- **logging** (13 connections)
- **telegram_ext** (12 connections)
- **message_handler.py** (9 connections) — `bot/handlers/message_handler.py`
- **Обработчик авторизации пользователей** (1 connections) — `bot/handlers/auth.py`
- **Глобальный обработчик сообщений** (1 connections) — `bot/handlers/message_handler.py`
- **Управление «экраном» бота — одно активное сообщение на чат. Нажатие на инлайн-…** (1 connections) — `bot/utils/ui.py`

## Relationships

- [Расписание и дедлайны: экраны](Расписание_и_дедлайны-_экраны.md) (14 shared connections)
- [Мой прогресс: экраны](Мой_прогресс-_экраны.md) (8 shared connections)
- [Вход по коду](Вход_по_коду.md) (8 shared connections)
- [Выбор модуля: обработчики](Выбор_модуля-_обработчики.md) (7 shared connections)
- [Меню уведомлений](Меню_уведомлений.md) (6 shared connections)
- [Главное меню и команды](Главное_меню_и_команды.md) (5 shared connections)
- [Обратная связь: обработчики](Обратная_связь-_обработчики.md) (5 shared connections)
- [Экран «Мои предметы»](Экран_«Мои_предметы».md) (5 shared connections)
- [Тесты подключения](Тесты_подключения.md) (4 shared connections)
- [Подтверждение выхода](Подтверждение_выхода.md) (4 shared connections)
- [Кнопка модуля в меню](Кнопка_модуля_в_меню.md) (3 shared connections)
- [Сервис авторизации](Сервис_авторизации.md) (2 shared connections)

## Source Files

- `bot/handlers/auth.py`
- `bot/handlers/commands.py`
- `bot/handlers/message_handler.py`
- `bot/utils/ui.py`

## Audit Trail

- EXTRACTED: 98 (99%)
- INFERRED: 1 (1%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*