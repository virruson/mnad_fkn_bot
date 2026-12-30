# Задача 11. Граф проекта (graphify) — промт для разработчика

Дизайнер не нужен.

## Зачем

Перед каждым новым ТЗ архитектор вручную ищет по коду, что задето, чтобы задачи не накладывались друг на друга (так было с маголего, модулями, прогрессом). Теперь у проекта есть **граф знаний**: код, ТЗ, макеты и моки связаны в одну сеть. По графу одной командой видно, кто вызывает функцию, какие ТЗ её касаются и что сломается при правке.

Граф уже построен (п. 1). Задача разработчика — сделать так, чтобы он был в репозитории, обновлялся сам и им пользовались.

## 1. Что уже сделано (архитектором)

В корне проекта лежит `graphify-out/`:

| Файл | Что это |
|---|---|
| `graph.json` | сам граф: около 1200 узлов, 3100 связей, 77 кластеров |
| `GRAPH_REPORT.md` | отчёт: узловые функции, неочевидные связи, кластеры, вопросы |
| `graph.html` | интерактивная карта, открывается в браузере без сервера |
| `wiki/` | вики проекта: `index.md` и по статье на каждый кластер (87 статей) |
| `.graphify_labels.json` | названия кластеров на русском |
| `manifest.json` | что и когда разобрано, нужен для инкрементального обновления |
| `cost.json` | сколько токенов ушло на разбор документов |
| `cache/` | кэш разбора (5,7 МБ), локальный |
| `.graphify_python`, `.graphify_root` | служебные, с путями машины, где строили |

Состав графа:
- **Код** (62 файла: `bot/`, `scripts/`, `tests/`, миграции, docker-compose) разобран парсером AST, без модели.
- **Документы** (26 ТЗ и макетов в `docs/`, README, architecture, history, db_structure) и **3 мока** (`docs/*_mock.png`) разобраны моделью. 207+ связей ведут из документов прямо в функции кода: например, `docs/done_in_deadlines_developer.md` → `without_done()`, `docs/ui_module.md` → `module_banner()`.
- Проверка целостности пройдена. 239 «висячих» связей — это импорты внешних библиотек (`telegram`, `logging`), так и должно быть.

Ключевые узлы (на них держится больше всего): `show_screen()` (55 связей), `show_deadlines()`, `now_msk()`, `show_deadline_chart()`, `display_name()`, `show_progress()`, `build_subject_buttons()`. Правка в них задевает полбота.

## 2. Установка (только на машине разработчика)

```bash
pip install graphifyy          # пакет пишется с двумя «y»
graphify --help
```
- **Не** добавлять в `requirements.txt` и **не** ставить на сервер: это инструмент разработки, боту в проде он не нужен.

## 3. Что хранить в git

Сейчас граф в git не попадёт. В `.gitignore` стоит `*.json`, он съест `graph.json` и `manifest.json`, а `graphify-out/` целиком не отслеживается.

В `.gitignore` добавить:
```gitignore
# graphify — граф проекта: в git только результат
!graphify-out/graph.json
!graphify-out/manifest.json
!graphify-out/.graphify_labels.json
graphify-out/cache/
graphify-out/cost.json
graphify-out/.graphify_python
graphify-out/.graphify_root
graphify-out/.graphify_*.json
graphify-out/.graphify_labels.pending.json
graphify-out/.graphify_labels.json.sig
graphify-out/.graph*.stale
graphify-out/20*/
graphify-out/memory/
```
- В репозиторий идут `graph.json`, `GRAPH_REPORT.md`, `graph.html`, `wiki/`, `manifest.json`, `.graphify_labels.json`.
- Не идут `cache/` (большой и восстанавливается), `.graphify_python` и `.graphify_root` (пути конкретной машины), временные `.graphify_*.json`, маркеры `*.stale` и папки-бэкапы с датой (`graphify-out/2026-11-10/`): их создаёт `graphify update` перед перезаписью.
- Проверить: `git status` показывает `graphify-out/graph.json`, `GRAPH_REPORT.md`, `graph.html`, `wiki/…`, а `cache/` не показывает.

В `.dockerignore` добавить `graphify-out/`. Иначе граф и кэш (около 9 МБ) попадут в контекст сборки образа бота.

## 4. Обновление графа

**Код — автоматически, бесплатно.**
```bash
graphify hook install     # git-хуки post-commit / post-checkout / post-merge
graphify hook status
```
- После каждого коммита хук пересобирает граф по изменённым `.py` (AST, без модели, секунды). Обновлённые `graph.json` и `GRAPH_REPORT.md` уходят в следующий коммит.
- Хук ставит и merge-driver для `graph.json`: при слиянии веток граф объединяется сам, без конфликта.
- Вручную: `graphify update .`
- Проверено на этом репозитории: после `graphify update .` узлы из `docs/` сохраняются, обновляется только изменённый код.
- После обновления часть кластеров может получить автоназвания по главной функции (латиницей) вместо русских. Это не ошибка: архитектор возвращает русские названия, когда обновляет документы.

**Документы — делает архитектор.** Разбор ТЗ и макетов стоит токенов модели. После каждого нового ТЗ или макета архитектор запускает `/graphify . --update` на своей машине: разбираются только новые и изменённые документы, кэш лежит у него. Разработчику для документов ничего делать не нужно, его хук их не трогает.

## 5. Как пользоваться (правило для каждой задачи)

Перед тем как трогать функцию:
```bash
graphify affected "without_done()"        # что сломается: вызовы, импорты, тесты, ТЗ
graphify explain "show_subject_card()"    # что это и с чем связано
graphify path "without_done()" "deadline_digest()"   # как две вещи связаны
graphify query "что зависит от get_view_module" --budget 2000
```
- Пример: `graphify affected "without_done()"` выдаёт `show_deadline_chart`, `build_subject_buttons`, `send_deadline_digest`, два теста и четыре ТЗ (дедлайны, маголего, модули, график). Это и есть список мест для проверки.
- В каждом новом ТЗ архитектор добавляет раздел **«Что задето (по графу)»** с выдачей `affected` по ключевым функциям. Разработчик сверяет с ним свой дифф.
- Имена узлов пишутся как в графе: функции со скобками `show_screen()`, документы — по заголовку («Задача 10. Выбор модуля»). Если имя неоднозначно, команда вернёт код 3 и список вариантов.

## 6. Вики и карта проекта

- В `README.md` добавить раздел «Карта проекта» со ссылками на `graphify-out/wiki/index.md` (с него начинать новому человеку), `graphify-out/graph.html` (открыть в браузере) и `graphify-out/GRAPH_REPORT.md`.
- Вики пересобирается вместе с графом: `graphify export wiki`. Архитектор делает это после обновления документов.

## 7. Агенту в ветке `codex` (по желанию)

Если код пишет Codex:
```bash
graphify codex install      # секция в AGENTS.md: сначала смотреть граф, потом grep
```
Тогда агент сам начинает с `graphify query` и `affected`. Для Claude Code то же самое делает `graphify claude install` (CLAUDE.md).

## 8. Чего не делать

- Не запускать полный пересбор документов (`graphify extract`) у себя: это платный разбор моделью, его делает архитектор.
- Не коммитить `cache/`, `.graphify_root`, `.graphify_python`.
- Не править `graph.json` руками: только через `graphify update` и хуки.

---

## Критерии готовности

- `git ls-files graphify-out` показывает `graph.json`, `GRAPH_REPORT.md`, `graph.html`, `wiki/index.md`, `manifest.json`, `.graphify_labels.json`, и в списке нет `cache/` и `.graphify_root`.
- `docker build` не тянет `graphify-out/` (виден по размеру контекста сборки).
- `graphify hook status` — хуки установлены. После тестового коммита с правкой в `bot/services/deadlines.py` `graph.json` обновился, а узлы из `docs/` не пропали.
- `graphify affected "without_done()"` на чистом клоне выдаёт тот же список, что в п. 5.
- В `README.md` есть раздел «Карта проекта».
- `requirements.txt` и Dockerfile не изменились.
