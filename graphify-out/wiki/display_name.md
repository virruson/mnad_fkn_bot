# display_name()

> God node · 29 connections · `bot/services/deadlines.py`

**Community:** [Список предметов (кнопки)](Список_предметов_кнопки.md)

## Connections by Relation

### calls
- [build_subject_buttons()](build_subject_buttons.md) `EXTRACTED`
- render() `EXTRACTED`
- render_deadline_digest() `EXTRACTED`
- toggle() `EXTRACTED`
- split_items() `EXTRACTED`
- describe() `EXTRACTED`
- cache_key() `EXTRACTED`
- _digest_line() `EXTRACTED`
- subject_label() `EXTRACTED`
- available_electives() `EXTRACTED`
- _module_lessons() `EXTRACTED`
- subject_label() `EXTRACTED`
- test_display_name() `EXTRACTED`

### contains
- services/deadlines.py `EXTRACTED`

### imports
- services/progress.py `EXTRACTED`
- schedule.py `EXTRACTED`
- deadline_chart.py `EXTRACTED`
- my_subjects.py `EXTRACTED`
- selection.py `EXTRACTED`
- test_deadlines.py `EXTRACTED`

### rationale_for
- Имя для кнопок и утреннего сообщения: short_name, полное или обрезка по слову. `EXTRACTED`

### references
- Subject `EXTRACTED`
- Задача 4. «Мой прогресс» `EXTRACTED`
- 1. Что уже сделано (архитектором) `INFERRED`
- Экран «📚 Мои предметы» (mysubj, mysubj_common, mysubj_el_<id>) `EXTRACTED`
- Правило сокращения названий (25 символов → short_name → обрезка 24+…) `INFERRED`
- Подпись к фото графика (Ближайший / Позже) `EXTRACTED`
- Нетекущий модуль: без «❗», сортировка по display_name, ВКР последней `EXTRACTED`
- short_name предмета (сокращение, эмодзи-метка 📜 ВКР) `INFERRED`

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*