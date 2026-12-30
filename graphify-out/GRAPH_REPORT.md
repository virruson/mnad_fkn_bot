# Graph Report - hse_bot  (2026-11-10)

## Corpus Check
- 89 files · ~53,486 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .jsonl 3, .ini 1)

## Summary
- 1202 nodes · 3124 edges · 77 communities (63 shown, 14 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 534 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `556c2c92`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- now_msk
- Расписание и дедлайны: экраны
- Importer
- Миграции Alembic
- Парсер расписания из Excel
- Модели БД и импорт расписания
- Мой прогресс: экраны
- services/progress.py
- Мой прогресс: макет и ввод оценки
- Обратная связь: обработчики
- Планировщик рассылок
- Тесты почты и подключения
- Архитектура и деплой
- Задача 4. «Мой прогресс»
- Дедлайны: ядро
- Тесты дедлайнов
- Выбор предметов (маголего): логика
- Текущий модуль
- Карточка предмета (блоки ДЗ / Квизы / КР / Экзамен / Формула)
- Объявления (announce)
- Экран «Мои предметы»
- deadline_chart.py
- Обратная связь: тексты
- Сердечки и пасхалки
- Обратная связь: макет
- import_deadlines.py
- Прогресс: макет потока
- Главное меню и обращения
- Тесты прогресса
- Меню уведомлений
- render_deadline_digest
- Недели модуля
- login_start
- Выбор модуля: макет
- Feedback
- Выбор модуля: мок-картинка
- Запросы расписания к БД
- get_screen_subjects
- Ответ автора студенту
- User
- import_schedule.py
- Смотримый модуль (view)
- Тесты модулей
- Кнопка модуля в меню
- Кнопки активностей прогресса
- Docker: сервис
- Тесты графика
- toast_opened
- Docker: сборка
- Формат scripts/deadlines.json (modules / subjects / deadlines)
- Docker: бот
- Docker: postgres
- Docker: сеть
- fmt_grade
- Плашка архивного модуля
- Фильтрация по выбору во всех разделах (дайджест, напоминания, дедлайны, график, прогресс, расписание)
- Docker: healthcheck
- Docker: тома
- AuthService
- Сданное: запросы
- Docker: зависимости
- Скрипт запуска
- compute
- logout
- auth_service.py
- parse_weights
- show_main_menu
- display_name
- ./scripts/users.sh (сводка / summary / csv)
- show_photo_screen
- _render_formula

## God Nodes (most connected - your core abstractions)
1. `show_screen()` - 57 edges
2. `show_deadline_chart()` - 30 edges
3. `show_deadlines()` - 30 edges
4. `now_msk()` - 30 edges
5. `display_name()` - 29 edges
6. `main()` - 26 edges
7. `build_subject_buttons()` - 26 edges
8. `show_progress()` - 26 edges
9. `answer()` - 23 edges
10. `Задача 10. Выбор модуля` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Archive Banner («🗂 Открыт 5 модуль · архив»)` --semantically_similar_to--> `«🗂 Открыт <b>5 модуль</b> · архив» — только для нетекущего модуля, иначе None.`  [INFERRED] [semantically similar]
  docs/module_switch_mock.png → bot/services/modules.py
- `Выбор оценки: сразу после отметки «сдано» или «Изменить / Поставить оценку».` --semantically_similar_to--> `Mark-done-then-grade two-step flow`  [INFERRED] [semantically similar]
  bot/services/progress.py → docs/progress_flow_mock.png
- `Оценка компонента: неоценённое = 0.` --semantically_similar_to--> `Правило: неоценённое = 0, особые правила не учтены`  [INFERRED] [semantically similar]
  bot/services/progress.py → docs/progress_flow_mock.png
- `Return-to-Current Button («🗂 Вернуться в 6 модуль»)` --semantically_similar_to--> `[ 🗂 Вернуться в 6 модуль ] — только в нетекущем модуле.`  [INFERRED] [semantically similar]
  docs/module_switch_mock.png → bot/services/modules.py
- `Строки кнопок [(текст, deadline_id), …]: по две в ряд, этапы — по одной. Если у…` --semantically_similar_to--> `Activity toggle buttons (two per row, ☐/✅)`  [INFERRED] [semantically similar]
  bot/services/progress.py → docs/progress_flow_mock.png

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Пайплайн загрузки дедлайнов: deadlines.json → deploy.sh → import_deadlines** — docs_deadlines_commands_deadlines_json, docs_deadlines_commands_deploy_script, docs_deadlines_commands_import_deadlines, scripts_deploy, scripts_import_deadlines [EXTRACTED 1.00]
- **Deadline Chart Visual Encoding Scheme** — docs_deadline_chart_mock_hw_encoding, docs_deadline_chart_mock_quiz_encoding, docs_deadline_chart_mock_thesis_stage_encoding, docs_deadline_chart_mock_penalty_window_hatching, docs_deadline_chart_mock_tentative_dashed [EXTRACTED 1.00]
- **Archive viewing flow: switch to module 5, browse, return to module 6** — docs_module_switch_mock_screen_module_choice, docs_module_switch_mock_screen_main_menu_archive, docs_module_switch_mock_screen_archive_deadlines, docs_module_switch_mock_screen_archive_week_schedule, docs_module_switch_mock_screen_current_deadlines [EXTRACTED 1.00]
- **Mark done → grade → recalculated накоп → correct flow** — docs_progress_flow_mock_subject_screen, docs_progress_flow_mock_grade_screen, docs_progress_flow_mock_subject_screen_recalculated, docs_progress_flow_mock_activity_screen [EXTRACTED 1.00]
- **Отметка «сдано» из прогресса распространяется на карточку, список, график и рассылку** — docs_progress_developer_user_progress_table, docs_done_in_deadlines_developer_done_helpers, docs_done_in_deadlines_developer_struck_card, docs_done_in_deadlines_developer_subject_list_filter, docs_done_in_deadlines_developer_chart_filter, docs_progress_developer_digest_skip_done [EXTRACTED 1.00]
- **Разделы, переключаемые выбором модуля** — docs_module_switch_designer_switched_sections, docs_ui_module_view_module, docs_ui_module_archive_deadlines, docs_ui_module_archive_progress, docs_ui_module_my_subjects_screen, docs_ui_module_module_week_schedule [EXTRACTED 1.00]
- **Фильтр «Мои предметы» во всех разделах через selection.py** — docs_magolego_developer_selection_module, bot_services_scheduler_daily_digest, bot_services_scheduler_deadline_digest, bot_handlers_deadlines_show_deadlines, bot_handlers_deadlines_show_deadline_chart, bot_handlers_progress, bot_handlers_schedule [EXTRACTED 1.00]
- **Фоновые сообщения мимо show_screen** — docs_deadlines_developer_deadline_digest, docs_announcements_developer_broadcast, docs_feedback_developer_author_reply, docs_thanks_counter_developer_easter_eggs, bot_utils_ui_show_screen [INFERRED 0.85]
- **Time Reference Frame (axis, today line, weekends)** — docs_deadline_chart_mock_date_axis, docs_deadline_chart_mock_today_line, docs_deadline_chart_mock_weekend_shading [INFERRED 0.85]
- **Indicators of a non-current (viewed) module** — docs_module_switch_mock_module_menu_button, docs_module_switch_mock_archive_banner, docs_module_switch_mock_return_to_current_button, docs_module_switch_mock_switch_toast [INFERRED 0.85]
- **Viewed-module state in bot/services/modules.py backing the mockup** — bot_services_modules_set_view, bot_services_modules_get_view_module, bot_services_modules_module_banner, bot_services_modules_view_back_button, bot_handlers_module_module_set, bot_handlers_module_module_now [INFERRED 0.85]
- **Накоп computation and rendering on subject screen** — docs_progress_flow_mock_accum_formula, docs_progress_flow_mock_component_table, docs_progress_flow_mock_unrated_zero_rule, bot_services_progress_compute, bot_services_progress_render_accum, bot_services_progress_render_table [INFERRED 0.85]
- **Конвенция «значок-переключатель» (☐/✅, 🤍/❤️, ✅ модуль)** — docs_ui_deadlines_notifications_menu, docs_ui_progress_status_marks, docs_ui_feedback_thanks_button, docs_ui_module_module_choose_screen [INFERRED 0.85]

## Communities (77 total, 14 thin omitted)

### Community 0 - "Выбор модуля: обработчики"
Cohesion: 0.25
Nodes (9): module_now(), module_set(), _not_authorized(), open_section(), show_module_screen(), _user(), now_msk(), answer() (+1 more)

### Community 1 - "Расписание и дедлайны: экраны"
Cohesion: 0.07
Nodes (39): auth_required(), wrapper(), _answer(), open_deadlines_from_digest(), open_section(), render_subject_card_screen(), show_deadline_chart(), show_deadlines() (+31 more)

### Community 2 - "Импорт дедлайнов"
Cohesion: 0.23
Nodes (4): import_modules: WARNING при пересечении дат модулей, cells(), Importer, parse_date()

### Community 3 - "Миграции Alembic"
Cohesion: 0.05
Nodes (21): get_url(), run_migrations_offline(), run_migrations_online(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade() (+13 more)

### Community 4 - "Парсер расписания из Excel"
Cohesion: 0.08
Nodes (25): Правка parse_block: «Встреча…» по умолчанию тип «Встреча», scripts/schedule_6module_parsed.jsonl (41 занятие), Изменения: новое «Встреча по ВКР» 02.11, обновлённые ссылки my.mts-link.ru, Сессия и пустые недели 14–20.12 показывают «занятий нет», Загрузка расписания 6 модуля, Что дальше: оценки по почте, ВКР, .ics, healthcheck, Роли: технический админ, админ курса, студент, Уведомление «занятие перенесено/отменено» (парсинг изменений) (+17 more)

### Community 5 - "Модели БД и импорт расписания"
Cohesion: 0.12
Nodes (8): Структура проекта (bot/, migrations/, postgres/init, Dockerfile*), LessonType, Module, Schedule, Stream, Subject, Teacher, users.stream_id и streams не удалять, перестать читать

### Community 6 - "Мой прогресс: экраны"
Cohesion: 0.11
Nodes (34): choose_electives_hint(), empty_text(), entry_button(), _deadline(), _grade_keyboard(), _id(), _mark_row(), _marks() (+26 more)

### Community 7 - "Прогресс: строки активностей"
Cohesion: 0.35
Nodes (9): format_activity_line(), grade_of(), is_done(), only_milestones(), ordered_activities(), render_list_line(), render_subject_screen(), _status() (+1 more)

### Community 8 - "Мой прогресс: макет и ввод оценки"
Cohesion: 0.13
Nodes (14): render_list_screen(), docs/progress_designer.md (Задача 4: «Мой прогресс»), Итог появляется только после оценки экзамена, «📈 Мой прогресс» на месте заглушки «📖 Предметы», Функция «📈 Мой прогресс»: отметки, оценки, накоп, Новый тип активности «Проект», 10-балльная шкала, один знак после запятой, Этапы ВКР — только отметка, без оценки (+6 more)

### Community 9 - "Обратная связь: обработчики"
Cohesion: 0.17
Nodes (13): _back(), close_answer(), _not_authorized(), _render(), show_feedback(), thanks(), _thanks_total(), _user() (+5 more)

### Community 10 - "Планировщик рассылок"
Cohesion: 0.20
Nodes (10): daily_digest(), _format_lesson(), plan_reminders(), _plan_reminders(), _reminder_users_query(), _schedule_reminders_for_user(), _send_reminder(), get_selection() (+2 more)

### Community 11 - "Тесты почты и подключения"
Cohesion: 0.21
Nodes (5): main(), test_gmail_app_password_needed(), test_send_email(), test_smtp_auth(), test_smtp_connection()

### Community 12 - "Архитектура и деплой"
Cohesion: 0.09
Nodes (24): architecture.txt (схема развёртывания), bot_container (Python app: код, логика, handlers), Docker Network bot_network, db_container (PostgreSQL: пользователи, подписки, коды), Volume db_data (./data/postgres, persistent), .env — секреты вне образа, bot/how_to.md (подготовка сервера), Операции docker-compose: up/logs/ps/restart/rebuild/stats (+16 more)

### Community 13 - "Сданное в дедлайнах"
Cohesion: 0.14
Nodes (19): without_done(), Таблица deadlines (kind, title, due_date, hard_due_date, penalty, is_tentative), Карточка предмета deadlines_subj_<id>, График: without_done до split_items; «✅ Всё на 2 недели сдано», Сокрытие строк BLOCK_MAX_LINES = 4: «ещё N закрытых», Общие хелперы get_done_deadlines / done_ids (services/deadlines.py), Строки hidden (пересдачи) в дедлайнах показываются как раньше, Обратимость: отметки не кэшируются («↩️ Не сдано» возвращает всё) (+11 more)

### Community 14 - "Дедлайны: ядро"
Cohesion: 0.20
Nodes (13): Deadline, days_left(), due_at(), format_deadline_line(), format_due(), hard_base_key(), is_past(), is_tbd() (+5 more)

### Community 15 - "Тесты дедлайнов"
Cohesion: 0.20
Nodes (18): done_ids(), render_subject_card(), dl(), subj(), test_card_hides_old_past_and_empty_subject(), test_card_matches_mockup(), test_card_past_after_due_time(), test_date_tbd_shown_as_text() (+10 more)

### Community 16 - "Выбор предметов (маголего): логика"
Cohesion: 0.21
Nodes (15): available_electives(), describe(), is_visible(), Selection, subject_filter(), visible_deadlines(), visible_subjects(), test_common_off_with_elective() (+7 more)

### Community 17 - "Текущий модуль"
Cohesion: 0.18
Nodes (14): get_current_module(), current_of(), get_current_module(), get_view(), get_view_module(), list_modules(), view_of(), Таблица modules (id, name, start_date, end_date) (+6 more)

### Community 18 - "Макеты дедлайнов и объявлений"
Cohesion: 0.07
Nodes (33): docs/announcements_designer.md (Задача 2: объявления о новинках), Экраны админа: текст, выбор кнопки, превью, отчёт о доставке, Шаблон объявления «📣 Новое в боте» (с кнопкой / без), docs/deadline_chart_designer.md (Задача 3: график дедлайнов), График дедлайнов «📊 Все на графике» (картинка matplotlib), Жёсткий срок со штрафом: полоса + заштрихованное окно «20.10 → 25.10», «Сегодня» — красная вертикальная линия, выходные подсвечены, docs/deadlines_designer.md (Задача 1: дедлайны и уведомления) (+25 more)

### Community 19 - "Объявления (announce)"
Cohesion: 0.19
Nodes (14): Сценарий /announce (ConversationHandler: текст → кнопка → превью → отправка), Таблица announcements (text, button, sent_at, delivered, failed), Рассылка объявления (is_verified AND news_enabled, пауза 0.05 с, отчёт админу), users.news_enabled, Переключатель «Новости бота» (четвёртый в меню уведомлений), Задача 2. Объявления о новинках, scripts.announce (--button / --subject / --news-only / --title / --silent), Кнопка «📚 Мои предметы» в объявлениях (BUTTONS mysubj, open_mysubj) (+6 more)

### Community 20 - "Экран «Мои предметы»"
Cohesion: 0.27
Nodes (7): open_my_subjects(), render(), toggle(), _user(), toggle_elective(), Экран «📚 Мои предметы» (mysubj, mysubj_common, mysubj_el_<id>), Экран «📚 Мои предметы» (отметка маголего)

### Community 21 - "График дедлайнов"
Cohesion: 0.05
Nodes (53): cache_key(), date_label(), _digest_line(), _fit(), width(), Item, _later_block(), merge_penalty_pairs() (+45 more)

### Community 22 - "Обратная связь: тексты"
Cohesion: 0.20
Nodes (11): author_message(), chat_id(), enabled(), notify_author(), person(), thanks_toast(), FEEDBACK_CHAT_ID / DEFAULT_CHAT_ID — группа обращений, Отправка автору: запись в БД остаётся даже при ошибке (+3 more)

### Community 23 - "Сердечки и пасхалки"
Cohesion: 0.18
Nodes (12): _delete_later(), celebration(), thanks_label(), thanks_message(), Кнопка «спасибо» fb_thanks (🤍/❤️, счётчик студентов), Автору — только на n = 1, 10, 25, 50, 100, Подпись кнопки: thanks_label(my_count, total), N — сумма сердечек, Пасхалки на 10, 15, 20…: одно эмодзи (CELEBRATION), удаление через 4 с (+4 more)

### Community 24 - "Обратная связь: макет"
Cohesion: 0.12
Nodes (17): answer_message(), input_prompt(), input_title(), quote(), docs/feedback_designer.md (Задача 6: обратная связь), Автор отвечает в своём чате, ответ приходит студенту в бот, «✏️ Неточность?» в карточке предмета — автор видит предмет, Предупреждение на вводе: автор увидит имя студента (+9 more)

### Community 25 - "Импорт из Google Sheet и отметки"
Cohesion: 0.15
Nodes (9): UserProgress, --prune не удаляет дедлайны с отметками студентов, Импорт: ELECTIVE_STREAM в import_schedule, поле "elective" в deadlines.json, Защита отметок при импорте (--prune не удаляет, --force-prune), fetch_json(), fetch_tabs(), main(), parse_time() (+1 more)

### Community 26 - "Прогресс: макет потока"
Cohesion: 0.23
Nodes (6): Component, Activity blocks: ДЗ / Квизы/КР / Экзамен, Activity line format (✅ grade · №N · date), Бонусная активность (Practice 3 · бонус), Component table (average · graded N из M), Экран предмета (subject progress screen)

### Community 27 - "Главное меню и обращения"
Cohesion: 0.22
Nodes (9): _build_main_menu_keyboard(), screen_text(), ADMIN_IDS в .env (доступ к /announce), Callback'и fb, fb_thanks, fb_write, fb_write_s_, fb_write_r_, Кнопка «💬 Обратная связь» в главном меню (callback fb, /feedback), Приватность обращений (видит только автор), Экран «💬 Обратная связь» (fb), Задача 6. Обратная связь (+1 more)

### Community 28 - "Тесты прогресса"
Cohesion: 0.25
Nodes (9): dl(), mark(), test_digest_skips_done_and_its_hard_deadline(), test_labels_and_grade_parsing(), test_partially_graded_component(), test_recsys_per_item_weights(), test_rl_without_exam(), test_subject_without_weights() (+1 more)

### Community 29 - "Меню уведомлений"
Cohesion: 0.26
Nodes (10): _get_user(), notify_menu(), notify_toggle(), _render_menu(), _require_auth(), _status_line(), replan_reminders_for_user(), Четвёртый переключатель «Новости бота» (+2 more)

### Community 30 - "Рассылка дедлайнов"
Cohesion: 0.12
Nodes (13): get_digest_deadlines(), render_deadline_digest(), send_deadline_digest(), 2. Установка (только на машине разработчика), 3. Что хранить в git, 4. Обновление графа, 5. Как пользоваться (правило для каждой задачи), 6. Вики и карта проекта (+5 more)

### Community 31 - "Недели модуля"
Cohesion: 0.23
Nodes (11): is_latin(), name_key(), nearest_week(), render_week(), schedule_screen_text(), week_bounds(), week_count(), weeks_word() (+3 more)

### Community 32 - "Вход по коду"
Cohesion: 0.17
Nodes (6): cancel(), get_code(), get_email(), login_start(), handle_all_messages(), Экран после выхода с кнопкой «🔐 Авторизоваться»

### Community 33 - "Выбор модуля: макет"
Cohesion: 0.16
Nodes (16): docs/module_switch_designer.md (Задача 10: выбор модуля), В архивном модуле можно ставить отметки и оценки, Плашка «какой модуль открыт» на экранах нетекущего модуля, «📊 Все на графике» есть только в текущем модуле, Один значок модуля в меню и в плашке, Выбор модуля (просмотр архивного / будущего модуля), С началом нового модуля выбор у всех сбрасывается на текущий, Переключаются: Дедлайны, Мой прогресс, Мои предметы, Расписание (+8 more)

### Community 34 - "Обращения: лимит"
Cohesion: 0.16
Nodes (11): Feedback, limit_text(), limit_until(), not_text(), too_long(), Таблица feedback (id, created_at, context, answered_at), Лимит обращений: 5 в сутки, Лимит 5 обращений в сутки (+3 more)

### Community 35 - "Выбор модуля: мок-картинка"
Cohesion: 0.23
Nodes (14): choose_screen_text(), dates_label(), Deadlines Chart Button («📊 Все на графике»), Module Dates List (5: 05.09–01.11, 6: 02.11–20.12, 7: 11.01–14.03), Module Button in Main Menu («N модуль · статус»), Module Switch UI Mockup (МНАД бот, 6 screens), Screen 4: Archived Module Deadlines, Screen 5: Archived Module Schedule by Week (+6 more)

### Community 36 - "Запросы расписания к БД"
Cohesion: 0.25
Nodes (10): _schedule_query(), postgres/init/db_structure.txt (схема БД расписания), Таблица lesson_types (Лекция/Семинар/КР), Таблица schedule (занятия, zoom_link), Индексы schedule (date, stream+date, teacher+date), Запрос расписания (JOIN справочников, lesson_date >= CURRENT_DATE), Начальные данные (типы занятий, предметы, преподаватели, потоки), Таблица streams (потоки) (+2 more)

### Community 37 - "Предметы модуля и маголего"
Cohesion: 0.20
Nodes (8): UserElective, get_module_subjects(), get_screen_subjects(), module_subject_ids(), get_available_electives(), bot/services/selection.py: Selection, get_selection, is_visible, subject_filter, get_available_electives, Таблица user_electives (user_id, subject_id), Предметы модуля: занятия в датах + дедлайны в датах (+ будущие для текущего)

### Community 38 - "Ответ автора студенту"
Cohesion: 0.53
Nodes (5): author_reply(), _react(), Ответ студенту — reply на «💬 Обращение №N», доставлено 👍, Ответ автора reply'ем → сообщение студенту, реакция 👍, Доставка ответа: реакция 👍 / «⚠️ Не доставлено»

### Community 39 - "Пользователь и флаги"
Cohesion: 0.21
Nodes (11): User, Правило: первым двум переключателям нужна группа, users.thanked_at (спасибо один раз навсегда), users.common_enabled («Общие предметы»), Карточки по прямой ссылке показываются даже для снятого предмета, subjects.is_elective, Меню уведомлений: «👥 Группа» → «📚 Мои предметы», убрать needs_group, новая строка статуса, Задача 5. Маголего — свой набор предметов у каждого студента (+3 more)

### Community 40 - "Импорт расписания"
Cohesion: 0.22
Nodes (10): Подсказка импорта «Новые предметы: …», Сухой импорт --dry-run --review-out и выкладка через deploy.sh, get_or_create(), import_rows(), is_for_review(), load_rows(), main(), parse_time() (+2 more)

### Community 41 - "Смотримый модуль (view)"
Cohesion: 0.31
Nodes (4): View, Кнопка «🗂 Вернуться в <текущий>» (module_now_<section>), Return-to-Current Button («🗂 Вернуться в 6 модуль»), test_view_back_button()

### Community 43 - "Кнопка модуля в меню"
Cohesion: 0.26
Nodes (9): _module_row(), get_view_by_telegram_id(), menu_label(), module_status(), status_word(), Кнопка модуля в главном меню «🗂 <name> · текущий|архив|скоро», Module Status Labels (текущий / архив / скоро), Кнопка «🗂 N модуль · статус» первой строкой главного меню (+1 more)

### Community 44 - "Кнопки активностей прогресса"
Cohesion: 0.33
Nodes (7): activity_buttons(), _cut(), render_input_prompt(), short_label(), short_label_parts(), Activity toggle buttons (two per row, ☐/✅), Кнопки активностей (две в ряд, подпись до 14 символов)

### Community 45 - "Docker: сервис"
Cohesion: 0.20
Nodes (10): container_name, depends_on, environment, image, networks, ports, profiles, restart (+2 more)

### Community 48 - "Подсказки выбора модуля"
Cohesion: 0.67
Nodes (4): toast_already(), toast_opened(), Switch Confirmation Toast («Открыт N модуль · статус»), Подсказки query.answer при выборе модуля

### Community 49 - "Docker: сборка"
Cohesion: 0.22
Nodes (9): context, dockerfile, build, command, container_name, environment, networks, volumes (+1 more)

### Community 50 - "Деплой и команды дедлайнов"
Cohesion: 0.15
Nodes (13): docs/deadlines_commands.md (Дедлайны: команды), Миграции alembic: версия БД и откат downgrade -1, create: true — предмет вне расписания (ВКР), Типы дедлайнов: ДЗ / Квиз / КВИЗ/КР / КР / Экзамен / Этап / Проект 🛠, Формат scripts/deadlines.json (modules / subjects / deadlines), ./scripts/deploy.sh — pull, сборка, миграция, импорт дедлайнов, Тест рассылки дедлайнов на дату (send_deadline_digest), elective: true — маголего вне расписания (поток «Маголего») (+5 more)

### Community 51 - "Docker: бот"
Cohesion: 0.25
Nodes (8): build, container_name, env_file, environment, networks, restart, volumes, bot

### Community 52 - "Docker: postgres"
Cohesion: 0.25
Nodes (8): container_name, environment, image, networks, ports, restart, volumes, postgres

### Community 53 - "Docker: сеть"
Cohesion: 0.29
Nodes (6): driver, name, networks, mnad_network, services, version

### Community 54 - "Прогресс: экраны оценки"
Cohesion: 0.20
Nodes (10): _context_line(), fmt_grade(), render_activity_screen(), render_grade_screen(), subject_label(), Экран активности (edit / remove mark), Экран выбора оценки (grade selection), Мой прогресс: UI flow mockup (4 steps) (+2 more)

### Community 55 - "Плашка архивного модуля"
Cohesion: 0.31
Nodes (5): module_banner(), set_view(), with_banner(), Плашка module_banner(view_module, today), Archive Banner («🗂 Открыт 5 модуль · архив»)

### Community 56 - "Рассылка: дайджест и напоминания"
Cohesion: 0.29
Nodes (10): deadline_digest(), Рассылка дедлайнов deadline_digest (за 4, 2, 1 дн, 10:00 МСК), Развязка дайджеста и напоминаний в scheduler.py, Импорт дедлайнов scripts/import_deadlines.py (upsert, --dry-run, вкладки «Дедлайны» и «Формулы»), Флаги users.digest_enabled / reminders_enabled / deadlines_enabled, Меню «🔔 Уведомления»: три независимых переключателя, Переименование «Задания» → «⏰ Дедлайны» (callback deadlines, /deadlines), Задача 1. Дедлайны и уведомления (+2 more)

### Community 57 - "Docker: healthcheck"
Cohesion: 0.40
Nodes (5): interval, retries, test, timeout, healthcheck

### Community 58 - "Docker: тома"
Cohesion: 0.40
Nodes (5): name, name, volumes, pgadmin_data, postgres_data

### Community 61 - "Docker: зависимости"
Cohesion: 0.50
Nodes (4): depends_on, postgres, condition, depends_on

### Community 67 - "Прогресс: расчёт накопа"
Cohesion: 0.28
Nodes (10): compute(), fmt_accum(), fmt_avg(), _q(), _render_accum(), _render_table(), Score, _sort_weight_key() (+2 more)

### Community 68 - "Подтверждение выхода"
Cohesion: 0.26
Nodes (7): logout(), logout_confirm(), Callback'и logout, logout_confirm, back_to_menu, Экран подтверждения выхода (logout → «Да, выйти» / «◀️ Остаться»), Команда /logout показывает тот же экран подтверждения, Баг: напоминания за 15 мин приходят после выхода — replan + проверка is_verified в _send_reminder, Задача 7. Подтверждение выхода

### Community 71 - "Веса формул"
Cohesion: 0.28
Nodes (7): parse_weights(), weights_sum_ok(), weights предмета — веса накопа (hw|quiz|test|project|exam, сумма 1.0), Расчёт накопа services/progress.py (накоп, максимум, итог), subjects.grading_weights JSONB — веса по кодам типов (hw, quiz, exam, hw:№1…), Нет весов формулы — «формула не задана — накоп не считается», _weights_cell()

### Community 72 - "Главное меню и команды"
Cohesion: 0.43
Nodes (4): button_callback(), help_command(), show_main_menu(), start()

### Community 73 - "Список предметов (кнопки)"
Cohesion: 0.43
Nodes (5): build_subject_buttons(), display_name(), 1. Что уже сделано (архитектором), Нетекущий модуль: без «❗», сортировка по display_name, ВКР последней, Общая сортировка списка предметов с флагом mark_urgent

### Community 74 - "Сводка пользователей"
Cohesion: 0.50
Nodes (4): ./scripts/users.sh (сводка / summary / csv), вериф = f — вышел через «🚪 Выйти», psql_run(), users.sh script

## Ambiguous Edges - Review These
- `fetch_tabs()` → `gspread 6.1.2`  [AMBIGUOUS]
  requirements.txt · relation: references

## Knowledge Gaps
- **23 isolated node(s):** `Логирование отправки уведомлений (NOTIFY)`, `Volume db_data (./data/postgres, persistent)`, `.env — секреты вне образа`, `Подготовка Ubuntu-сервера: Docker + Docker Compose`, `Бэкап и восстановление БД через pg_dump` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 327 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `show_screen()` connect `Мой прогресс: экраны` to `now_msk`, `Расписание и дедлайны: экраны`, `Feedback`, `logout`, `auth.py`, `Ответ автора студенту`, `show_main_menu`, `Обратная связь: обработчики`, `display_name`, `show_photo_screen`, `Задача 4. «Мой прогресс»`, `Объявления (announce)`, `Экран «Мои предметы»`, `deadline_chart.py`, `Фильтрация по выбору во всех разделах (дайджест, напоминания, дедлайны, график, прогресс, расписание)`, `Главное меню и обращения`, `Меню уведомлений`, `render_deadline_digest`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `show_screen()` (e.g. with `1. Что уже сделано (архитектором)` and `5. Как пользоваться (правило для каждой задачи)`) actually correct?**
  _`show_screen()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Логирование отправки уведомлений (NOTIFY)`, `Volume db_data (./data/postgres, persistent)`, `.env — секреты вне образа` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Расписание и дедлайны: экраны` be split into smaller, more focused modules?**
  _Cohesion score 0.0716297786720322 - nodes in this community are weakly interconnected._
- **Why does `display_name()` connect `display_name` to `Расписание и дедлайны: экраны`, `Модели БД и импорт расписания`, `services/progress.py`, `Задача 4. «Мой прогресс»`, `Дедлайны: ядро`, `Тесты дедлайнов`, `Выбор предметов (маголего): логика`, `Формат scripts/deadlines.json (modules / subjects / deadlines)`, `Карточка предмета (блоки ДЗ / Квизы / КР / Экзамен / Формула)`, `Экран «Мои предметы»`, `deadline_chart.py`, `fmt_grade`, `render_deadline_digest`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `show_deadline_chart()` (e.g. with `main()` and `График дедлайнов «📊 Все на графике» (картинка matplotlib)`) actually correct?**
  _`show_deadline_chart()` has 8 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `fetch_tabs()` and `gspread 6.1.2`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._