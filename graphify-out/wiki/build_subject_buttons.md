# build_subject_buttons()

> God node · 26 connections · `bot/services/deadlines.py`

**Community:** [Список предметов (кнопки)](Список_предметов_кнопки.md)

## Connections by Relation

### calls
- [show_deadlines()](show_deadlines.md) `EXTRACTED`
- [display_name()](display_name.md) `EXTRACTED`
- [show_progress()](show_progress.md) `EXTRACTED`
- without_done() `EXTRACTED`
- due_at() `EXTRACTED`
- is_past() `EXTRACTED`
- is_urgent() `EXTRACTED`
- name_key() `EXTRACTED`
- test_date_tbd_shown_as_text() `EXTRACTED`
- test_vkr_button_always_last() `EXTRACTED`
- test_archive_order_without_urgency() `EXTRACTED`
- test_done_does_not_make_subject_urgent() `EXTRACTED`
- test_subject_buttons_order() `EXTRACTED`

### contains
- services/deadlines.py `EXTRACTED`

### imports
- handlers/progress.py `EXTRACTED`
- handlers/deadlines.py `EXTRACTED`
- test_deadlines.py `EXTRACTED`
- test_modules.py `EXTRACTED`

### rationale_for
- \[(subject_id, текст_кнопки), ...\] в порядке: срочные, дальше по ближайшему… `EXTRACTED`

### references
- Экран «⏰ Дедлайны» (список предметов) `INFERRED`
- 1. Что уже сделано (архитектором) `INFERRED`
- datetime `EXTRACTED`
- 5. Как пользоваться (правило для каждой задачи) `INFERRED`
- Нетекущий модуль: без «❗», сортировка по display_name, ВКР последней `EXTRACTED`
- Список «⏳ Дедлайны»: сданное не участвует в «❗» и сортировке `EXTRACTED`
- Общая сортировка списка предметов с флагом mark_urgent `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*