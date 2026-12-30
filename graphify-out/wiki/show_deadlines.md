# show_deadlines()

> God node · 30 connections · `bot/handlers/deadlines.py`

**Community:** [Расписание и дедлайны: экраны](Расписание_и_дедлайны-_экраны.md)

## Connections by Relation

### calls
- [show_screen()](show_screen.md) `EXTRACTED`
- [show_deadline_chart()](show_deadline_chart.md) `EXTRACTED`
- [now_msk()](now_msk.md) `EXTRACTED`
- [build_subject_buttons()](build_subject_buttons.md) `EXTRACTED`
- get_screen_subjects() `EXTRACTED`
- open_section() `EXTRACTED`
- get_available_electives() `EXTRACTED`
- get_subject_deadlines() `EXTRACTED`
- open_section() `EXTRACTED`
- open_deadlines_from_digest() `EXTRACTED`
- get_selection_by_telegram_id() `EXTRACTED`
- entry_button() `EXTRACTED`
- choose_electives_hint() `EXTRACTED`
- render_deadlines_screen() `EXTRACTED`
- _answer() `EXTRACTED`
- visible_subjects() `EXTRACTED`
- get_done_for_telegram_id() `EXTRACTED`
- empty_text() `EXTRACTED`

### contains
- handlers/deadlines.py `EXTRACTED`

### imports
- main.py `EXTRACTED`
- module.py `EXTRACTED`

### indirect_call
- [main()](main.md) `INFERRED`

### rationale_for
- Список предметов смотримого модуля (кнопка «⏳ Дедлайны», /deadlines, /tasks). `EXTRACTED`

### references
- Фильтрация по выбору во всех разделах (дайджест, напоминания, дедлайны, график, прогресс, расписание) `EXTRACTED`
- Экран «⏰ Дедлайны» (список предметов) `INFERRED`
- 1. Что уже сделано (архитектором) `INFERRED`
- Update `EXTRACTED`
- DEFAULT_TYPE `EXTRACTED`
- Экран «⏰ Дедлайны» (список предметов) `INFERRED`
- /deadlines (алиас /tasks) `INFERRED`

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*