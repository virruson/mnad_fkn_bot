# Импорт из Google Sheet и отметки

> 17 nodes

## Key Concepts

- **import_deadlines.py** (32 connections) — `scripts/import_deadlines.py`
- **UserProgress** (12 connections) — `bot/models/__init__.py`
- **.prune_deadlines()** (6 connections) — `scripts/import_deadlines.py`
- **fetch_json()** (5 connections) — `scripts/import_deadlines.py`
- **main()** (5 connections) — `scripts/import_deadlines.py`
- **fetch_tabs()** (4 connections) — `scripts/import_deadlines.py`
- **run()** (4 connections) — `scripts/import_deadlines.py`
- **--prune не удаляет дедлайны с отметками студентов** (3 connections) — `docs/deadlines_commands.md`
- **Импорт: ELECTIVE_STREAM в import_schedule, поле "elective" в deadlines.json** (3 connections) — `docs/magolego_developer.md`
- **parse_time()** (2 connections) — `scripts/import_deadlines.py`
- **Защита отметок при импорте (--prune не удаляет, --force-prune)** (2 connections) — `docs/progress_developer.md`
- **.__repr__()** (1 connections) — `bot/models/__init__.py`
- **Отметка студента по дедлайну: сдано и оценка. Видит только владелец.** (1 connections) — `bot/models/__init__.py`
- **Загрузка дедлайнов, формул оценивания и модулей в БД. Источник по умолчанию —…** (1 connections) — `scripts/import_deadlines.py`
- **Удаляет дедлайны, которых больше нет в источнике (переименованные, отменённые).…** (1 connections) — `scripts/import_deadlines.py`
- **{название вкладки: строки без заголовка}. Отсутствующая вкладка → None.** (1 connections) — `scripts/import_deadlines.py`
- **deadlines.json → те же строки, что и вкладки Google Sheet.** (1 connections) — `scripts/import_deadlines.py`

## Relationships

- [Импорт дедлайнов](Импорт_дедлайнов.md) (7 shared connections)
- [Модели БД и импорт расписания](Модели_БД_и_импорт_расписания.md) (6 shared connections)
- [Деплой и команды дедлайнов](Деплой_и_команды_дедлайнов.md) (5 shared connections)
- [Веса формул](Веса_формул.md) (4 shared connections)
- [Дедлайны: ядро](Дедлайны-_ядро.md) (3 shared connections)
- [Сданное в дедлайнах](Сданное_в_дедлайнах.md) (3 shared connections)
- [Мой прогресс: экраны](Мой_прогресс-_экраны.md) (2 shared connections)
- [Объявления (announce)](Объявления_announce.md) (2 shared connections)
- [Тесты подключения](Тесты_подключения.md) (2 shared connections)
- [Импорт расписания](Импорт_расписания.md) (2 shared connections)
- [Мой прогресс: макет и ввод оценки](Мой_прогресс-_макет_и_ввод_оценки.md) (1 shared connections)
- [Архитектура и деплой](Архитектура_и_деплой.md) (1 shared connections)

## Source Files

- `bot/models/__init__.py`
- `docs/deadlines_commands.md`
- `docs/magolego_developer.md`
- `docs/progress_developer.md`
- `scripts/import_deadlines.py`

## Audit Trail

- EXTRACTED: 54 (84%)
- INFERRED: 9 (14%)
- AMBIGUOUS: 1 (2%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*