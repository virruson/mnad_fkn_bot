# show_deadline_chart()

> God node · 30 connections · `bot/handlers/deadlines.py`

**Community:** [Расписание и дедлайны: экраны](Расписание_и_дедлайны-_экраны.md)

## Connections by Relation

### calls
- [show_screen()](show_screen.md) `EXTRACTED`
- [now_msk()](now_msk.md) `EXTRACTED`
- [show_deadlines()](show_deadlines.md) `EXTRACTED`
- without_done() `EXTRACTED`
- split_items() `EXTRACTED`
- visible_deadlines() `EXTRACTED`
- cache_key() `EXTRACTED`
- show_photo_screen() `EXTRACTED`
- is_tbd() `EXTRACTED`
- get_selection_by_telegram_id() `EXTRACTED`
- render_caption() `EXTRACTED`
- _answer() `EXTRACTED`
- get_done_for_telegram_id() `EXTRACTED`
- render_empty() `EXTRACTED`
- asyncio `EXTRACTED`

### conceptually_related_to
- Deadline Chart Mockup (Дедлайны на 2 недели) `INFERRED`

### contains
- handlers/deadlines.py `EXTRACTED`

### imports
- main.py `EXTRACTED`

### indirect_call
- [main()](main.md) `INFERRED`

### rationale_for
- «📊 Все на графике»: фото на 2 недели + подпись; пустое окно — текстовый экран.… `EXTRACTED`

### references
- Фильтрация по выбору во всех разделах (дайджест, напоминания, дедлайны, график, прогресс, расписание) `EXTRACTED`
- 1. Что уже сделано (архитектором) `INFERRED`
- График дедлайнов «📊 Все на графике» (картинка matplotlib) `INFERRED`
- График: without_done до split_items; «✅ Всё на 2 недели сдано» `EXTRACTED`
- Update `EXTRACTED`
- DEFAULT_TYPE `EXTRACTED`
- 5. Как пользоваться (правило для каждой задачи) `INFERRED`
- Кнопка «📊 Все на графике» на экране дедлайнов `INFERRED`
- «📊 Все на графике» — только в текущем модуле `INFERRED`
- График — только в текущем модуле `INFERRED`

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*