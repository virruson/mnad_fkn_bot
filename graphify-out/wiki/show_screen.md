# show_screen()

> God node · 57 connections · `bot/utils/ui.py`

**Community:** [Мой прогресс: экраны](Мой_прогресс-_экраны.md)

## Connections by Relation

### calls
- [show_deadline_chart()](show_deadline_chart.md) `EXTRACTED`
- [show_deadlines()](show_deadlines.md) `EXTRACTED`
- [show_progress()](show_progress.md) `EXTRACTED`
- progress_action() `EXTRACTED`
- show_main_menu() `EXTRACTED`
- render() `EXTRACTED`
- render_subject_card_screen() `EXTRACTED`
- _show_subject() `EXTRACTED`
- schedule_module_week() `EXTRACTED`
- show_schedule() `EXTRACTED`
- logout() `EXTRACTED`
- show_subject_card() `EXTRACTED`
- write_start() `EXTRACTED`
- _render_menu() `EXTRACTED`
- show_module_screen() `EXTRACTED`
- toggle() `EXTRACTED`
- _show_module_schedule() `EXTRACTED`
- logout_confirm() `EXTRACTED`
- progress_input_start() `EXTRACTED`
- progress_input_text() `EXTRACTED`
- *…and 11 more `calls` connection(s) not listed (lowest-degree first to go)*

### contains
- ui.py `EXTRACTED`

### imports
- handlers/progress.py `EXTRACTED`
- handlers/deadlines.py `EXTRACTED`
- schedule.py `EXTRACTED`
- handlers/feedback.py `EXTRACTED`
- my_subjects.py `EXTRACTED`
- module.py `EXTRACTED`
- auth.py `EXTRACTED`
- notifications.py `EXTRACTED`
- commands.py `EXTRACTED`

### rationale_for
- Показывает «экран» пользователю. Если update пришёл от нажатия инлайн-кнопки —… `EXTRACTED`

### references
- Задача 6. Обратная связь `EXTRACTED`
- Задача 4. «Мой прогресс» `EXTRACTED`
- Задача 1. Дедлайны и уведомления `EXTRACTED`
- 1. Что уже сделано (архитектором) `INFERRED`
- Рассылка объявления (is_verified AND news_enabled, пауза 0.05 с, отчёт админу) `EXTRACTED`
- Ввод обращения (ConversationHandler, 1–1000 символов, только текст) `EXTRACTED`
- Рассылка дедлайнов deadline_digest (за 4, 2, 1 дн, 10:00 МСК) `EXTRACTED`
- Ответ автора reply'ем → сообщение студенту, реакция 👍 `EXTRACTED`
- 5. Как пользоваться (правило для каждой задачи) `INFERRED`
- Экран подтверждения выхода (logout → «Да, выйти» / «◀️ Остаться») `EXTRACTED`
- Перерисовка не чаще 1 раза в секунду (thanks_last_render) `EXTRACTED`
- DEFAULT_TYPE `EXTRACTED`
- Update `EXTRACTED`
- Функция ui.show_photo_screen (фото ↔ текст) `EXTRACTED`
- Экран (show_screen) против фоновых сообщений `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*