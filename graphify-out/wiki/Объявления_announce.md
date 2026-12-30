# Объявления (announce)

> 20 nodes

## Key Concepts

- **announce.py** (29 connections) — `scripts/announce.py`
- **sys** (12 connections)
- **Задача 2. Объявления о новинках** (9 connections) — `docs/announcements_developer.md`
- **recipients()** (8 connections) — `scripts/announce.py`
- **Рассылка объявления (is_verified AND news_enabled, пауза 0.05 с, отчёт админу)** (7 connections) — `docs/announcements_developer.md`
- **argparse** (7 connections)
- **main()** (6 connections) — `scripts/announce.py`
- **asyncio** (6 connections)
- **find_subject()** (5 connections) — `scripts/announce.py`
- **users.news_enabled** (5 connections) — `docs/announcements_developer.md`
- **scripts.announce (--button / --subject / --news-only / --title / --silent)** (5 connections) — `docs/deadlines_commands.md`
- **Кнопка «📚 Мои предметы» в объявлениях (BUTTONS mysubj, open_mysubj)** (5 connections) — `docs/magolego_developer.md`
- **send()** (4 connections) — `scripts/announce.py`
- **Сценарий /announce (ConversationHandler: текст → кнопка → превью → отправка)** (4 connections) — `docs/announcements_developer.md`
- **build_message()** (3 connections) — `scripts/announce.py`
- **Таблица announcements (text, button, sent_at, delivered, failed)** (3 connections) — `docs/announcements_developer.md`
- **Переключатель «Новости бота» (четвёртый в меню уведомлений)** (3 connections) — `docs/announcements_developer.md`
- **Запуск: миграция + сразу объявление python -m scripts.announce --button mysubj** (3 connections) — `docs/magolego_developer.md`
- **Объявление «📣 Новое в боте» — всем, у кого включены «Новости бота».…** (1 connections) — `scripts/announce.py`
- **Предмет по полному или короткому имени (без учёта регистра).** (1 connections) — `scripts/announce.py`

## Relationships

- [Выбор предметов (маголего): логика](Выбор_предметов_маголего-_логика.md) (4 shared connections)
- [Пользователь и флаги](Пользователь_и_флаги.md) (4 shared connections)
- [Главное меню и обращения](Главное_меню_и_обращения.md) (4 shared connections)
- [Расписание и дедлайны: экраны](Расписание_и_дедлайны-_экраны.md) (4 shared connections)
- [Парсер расписания из Excel](Парсер_расписания_из_Excel.md) (4 shared connections)
- [Макеты дедлайнов и объявлений](Макеты_дедлайнов_и_объявлений.md) (3 shared connections)
- [Тесты подключения](Тесты_подключения.md) (3 shared connections)
- [Модели БД и импорт расписания](Модели_БД_и_импорт_расписания.md) (3 shared connections)
- [Рассылка: дайджест и напоминания](Рассылка-_дайджест_и_напоминания.md) (3 shared connections)
- [Импорт расписания](Импорт_расписания.md) (3 shared connections)
- [Планировщик рассылок](Планировщик_рассылок.md) (2 shared connections)
- [Пакет handlers](Пакет_handlers.md) (2 shared connections)

## Source Files

- `docs/announcements_developer.md`
- `docs/deadlines_commands.md`
- `docs/magolego_developer.md`
- `scripts/announce.py`

## Audit Trail

- EXTRACTED: 74 (83%)
- INFERRED: 15 (17%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*