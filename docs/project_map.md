# Карта бота

Один раздел — одна функция бота: где код, где ТЗ и макеты, ключевые функции (самые связанные по графу) и с чем раздел сильнее всего связан. Собрано автоматически из `graphify-out/graph.json`.

## 📅 Расписание
«📅 Расписание», выбор периода, недели модуля

- **Код:** `handlers/schedule.py`, `utils/database.py`, `scripts/import_schedule.py`, `scripts/parse_schedule.py`, `scripts/check_schedule_changes.py`
- **ТЗ и макеты:** `docs/schedule_6module_developer.md`
- **Ключевые функции:** `schedule_module_week()`, `show_schedule()`, `_show_module_schedule()`, `_show_period()`
- **Сильнее всего связан с:** 🏠 Меню и экраны, 🗄 База данных, ⏳ Дедлайны

## 🔔 Уведомления и рассылки
меню переключателей, дайджест 10:00, напоминания за 15 мин, дедлайны за 4/2/1 дн

- **Код:** `handlers/notifications.py`, `services/scheduler.py`
- **ТЗ и макеты:** `docs/deadlines_developer.md`
- **Ключевые функции:** `_render_menu()`, `replan_reminders_for_user()`, `send_deadline_digest()`, `notify_toggle()`
- **Сильнее всего связан с:** 📚 Мои предметы (маголего), ⏳ Дедлайны, 🏠 Меню и экраны

## ⏳ Дедлайны
список предметов, карточка предмета, сданное вычеркнуто

- **Код:** `handlers/deadlines.py`, `services/deadlines.py`, `scripts/import_deadlines.py`, `scripts/deadlines.json`
- **ТЗ и макеты:** `docs/deadlines_developer.md`, `docs/deadlines_designer.md`, `docs/ui_deadlines.md`, `docs/done_in_deadlines_developer.md`, `docs/deadlines_commands.md`
- **Ключевые функции:** `now_msk()`, `show_deadline_chart()`, `show_deadlines()`, `display_name()`
- **Сильнее всего связан с:** 📚 Мои предметы (маголего), 🗄 База данных, 📈 Мой прогресс

## 📊 График дедлайнов
картинка на 2 недели

- **Код:** `services/deadline_chart.py`
- **ТЗ и макеты:** `docs/deadline_chart_developer.md`, `docs/deadline_chart_designer.md`, `docs/deadline_chart_design.md`, `docs/deadline_chart_mock.png`
- **Ключевые функции:** `render()`, `split_items()`, `cache_key()`, `date_label()`
- **Сильнее всего связан с:** ⏳ Дедлайны, 🗄 База данных

## 📈 Мой прогресс
отметки «сдано», оценки, накоп по формуле

- **Код:** `handlers/progress.py`, `services/progress.py`
- **ТЗ и макеты:** `docs/progress_developer.md`, `docs/progress_designer.md`, `docs/ui_progress.md`, `docs/progress_flow_mock.png`
- **Ключевые функции:** `show_progress()`, `progress_action()`, `_show_subject()`, `compute()`
- **Сильнее всего связан с:** ⏳ Дедлайны, 🏠 Меню и экраны, 📚 Мои предметы (маголего)

## 📚 Мои предметы (маголего)
общие предметы + свои маголего, фильтр для всех разделов

- **Код:** `handlers/my_subjects.py`, `services/selection.py`
- **ТЗ и макеты:** `docs/magolego_developer.md`
- **Ключевые функции:** `get_selection()`, `render()`, `is_visible()`, `get_available_electives()`
- **Сильнее всего связан с:** ⏳ Дедлайны, 🔔 Уведомления и рассылки, 📈 Мой прогресс

## 🗂 Выбор модуля
текущий / архив / скоро, плашка архива

- **Код:** `handlers/module.py`, `services/modules.py`
- **ТЗ и макеты:** `docs/module_switch_developer.md`, `docs/module_switch_designer.md`, `docs/ui_module.md`, `docs/module_switch_mock.png`
- **Ключевые функции:** `module_now()`, `module_set()`, `show_module_screen()`, `get_current_module()`
- **Сильнее всего связан с:** 🏠 Меню и экраны, ⏳ Дедлайны, 🗄 База данных

## 💬 Обратная связь
спасибо-сердечки, обращения автору, ответ reply

- **Код:** `handlers/feedback.py`, `services/feedback.py`
- **ТЗ и макеты:** `docs/feedback_developer.md`, `docs/feedback_designer.md`, `docs/ui_feedback.md`, `docs/thanks_counter_developer.md`
- **Ключевые функции:** `write_start()`, `thanks()`, `show_feedback()`, `author_reply()`
- **Сильнее всего связан с:** 🏠 Меню и экраны, ⏳ Дедлайны, 🗄 База данных

## 📣 Объявления
рассылка всем скриптом

- **Код:** `scripts/announce.py`
- **ТЗ и макеты:** `docs/announcements_developer.md`, `docs/announcements_designer.md`
- **Ключевые функции:** `recipients()`, `main()`, `find_subject()`, `send()`
- **Сильнее всего связан с:** 📚 Мои предметы (маголего), 🗄 База данных, 📅 Расписание

## 🔐 Вход и выход
вход по коду на почту, подтверждение выхода

- **Код:** `handlers/auth.py`, `services/auth_service.py`, `handlers/message_handler.py`
- **ТЗ и макеты:** `docs/logout_confirm_developer.md`
- **Ключевые функции:** `logout()`, `logout_confirm()`, `login_start()`, `get_code()`
- **Сильнее всего связан с:** 🏠 Меню и экраны, 🔔 Уведомления и рассылки, 📅 Расписание

## 🏠 Меню и экраны
главное меню, «один экран на чат»

- **Код:** `handlers/commands.py`, `utils/ui.py`, `main.py`
- **ТЗ и макеты:** —
- **Ключевые функции:** `show_screen()`, `main()`, `answer()`, `show_main_menu()`
- **Сильнее всего связан с:** 📅 Расписание, ⏳ Дедлайны, 🗂 Выбор модуля

## 🗄 База данных
модели и миграции

- **Код:** `models/__init__.py` + миграции
- **ТЗ и макеты:** —
- **Ключевые функции:** `.full_name()`, `.__repr__()`, `.__repr__()`, `.__repr__()`
- **Сильнее всего связан с:** ⏳ Дедлайны, 📅 Расписание, 📚 Мои предметы (маголего)

## Самые опасные места для правок
Функции, через которые проходит больше всего связей: правка в них задевает много разделов.

- `show_screen()` — 57 связей, `utils/ui.py`
- `now_msk()` — 30 связей, `services/deadlines.py`
- `show_deadline_chart()` — 30 связей, `handlers/deadlines.py`
- `show_deadlines()` — 30 связей, `handlers/deadlines.py`
- `display_name()` — 29 связей, `services/deadlines.py`
- `main()` — 26 связей, `main.py`
