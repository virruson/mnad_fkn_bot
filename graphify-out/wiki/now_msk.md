# now_msk()

> God node · 30 connections · `bot/services/deadlines.py`

**Community:** [Выбор модуля: обработчики](Выбор_модуля-_обработчики.md)

## Connections by Relation

### calls
- [show_deadline_chart()](show_deadline_chart.md) `EXTRACTED`
- [show_deadlines()](show_deadlines.md) `EXTRACTED`
- [show_progress()](show_progress.md) `EXTRACTED`
- render() `EXTRACTED`
- render_subject_card_screen() `EXTRACTED`
- schedule_module_week() `EXTRACTED`
- write_start() `EXTRACTED`
- send_deadline_digest() `EXTRACTED`
- thanks() `EXTRACTED`
- module_now() `EXTRACTED`
- module_set() `EXTRACTED`
- show_module_screen() `EXTRACTED`
- _show_module_schedule() `EXTRACTED`
- _module_row() `EXTRACTED`
- author_reply() `EXTRACTED`
- write_text() `EXTRACTED`

### conceptually_related_to
- Today Line (red vertical at left edge) `INFERRED`

### contains
- services/deadlines.py `EXTRACTED`

### imports
- handlers/progress.py `EXTRACTED`
- handlers/deadlines.py `EXTRACTED`
- schedule.py `EXTRACTED`
- scheduler.py `EXTRACTED`
- handlers/feedback.py `EXTRACTED`
- my_subjects.py `EXTRACTED`
- module.py `EXTRACTED`
- commands.py `EXTRACTED`

### rationale_for
- Текущее время МСК без tzinfo — в БД даты и время хранятся «наивными». `EXTRACTED`

### references
- 1. Что уже сделано (архитектором) `INFERRED`
- datetime `EXTRACTED`
- Остаток «осталось N дн» / «сегодня» (календарные даты МСК) `INFERRED`

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*