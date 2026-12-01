# Дедлайны: команды

## Первый запуск

Мак:
```bash
cd ~/Claude/hse_bot
rm .git/index.lock                  # старый лок git (разово)
git add .gitignore bot scripts tests docs README.md requirements.txt
git commit -m "Дедлайны + переключатели уведомлений"
git push
```

Сервер:
```bash
cd ~/mnad_bot
./scripts/deploy.sh                 # pull + пересборка + миграция + импорт дедлайнов
docker-compose restart bot          # перезапуск после миграции
docker-compose logs --tail=20 bot | grep NOTIFY   # планировщик стартовал
```

## Обновить дедлайны

```bash
# мак: правим scripts/deadlines.json
git commit -am "Дедлайны" && git push
# сервер:
./scripts/deploy.sh                 # импорт запустится сам, если json изменился
```

## Формат scripts/deadlines.json

```json
{
  "modules":   [{"name": "5 модуль", "start": "05.09.2026", "end": "26.10.2026"}],
  "subjects":  [{"name": "Продвинутое машинное обучение", "short_name": "Продвинутое МО", "formula": "0.3·ДЗ + 0.2·Квизы + 0.5·КР"}],
  "deadlines": [{"subject": "Продвинутое машинное обучение", "type": "ДЗ", "title": "№1", "date": "03.10.2026", "time": "18:00"}]
}
```
- `subject` / `name` — точное название из расписания, иначе WARNING и пропуск
- `type` — ДЗ / Квиз / КВИЗ/КР / КР / Экзамен / Этап (у экзамена `title` можно оставить пустым)
- предмета нет в расписании (ВКР) — в `subjects` добавить `"create": true`
- `short_name` с эмодзи (`📜 ВКР`) — так предмет помечается на кнопке и в рассылке
- `time` можно не писать → 23:59
- импорт добавляет и обновляет; с `--prune` (так запускает deploy.sh) ещё удаляет дедлайны, которых нет в json. При любом WARNING удаление пропускается
- дедлайн с отметками студентов («📈 Мой прогресс») `--prune` не удаляет (WARNING «есть отметки у N студентов»); удалить вместе с отметками — `--force-prune`. Поэтому дедлайн с отметками **не переименовывать**, только менять дату и время
- `"weights"` у предмета — веса для накопа: `{"hw": 0.5, "quiz": 0.2, "exam": 0.3}`; ключи `hw | quiz | test | project | exam | activity` или одна активность `"hw:№1"`; сумма 1.0. Активность может добавляться сверх основных весов 1.0 при наличии `cap:total`, иначе WARNING и веса не грузятся
- `"progress"` у дедлайна: `"hidden"` — не показывать в прогрессе (жёсткие сроки, пересдачи), `"bonus"` — бонус, вне накопа; без поля — обычная активность
- `type` `Проект` — новый тип (🛠), например проект RL
- `type` `Активность` с `"date": "без срока"` — оценка в «Моем прогрессе», без дедлайна, уведомлений и графика. Для ИИ-агентов: `{"project": 0.6, "exam": 0.4, "activity": 0.2, "cap:total": 10, "optional:exam": 1}`. `optional:exam` позволяет считать итог без оценки за экзамен.
- `"elective": true` у предмета — маголего, которого ещё нет в расписании (из расписания маголего определяется само: поток «Маголего»)

## Вручную на сервере

```bash
docker-compose exec bot python -m scripts.import_deadlines --dry-run   # что загрузится
docker-compose exec bot python -m scripts.import_deadlines             # загрузить
docker-compose exec bot python -m scripts.import_deadlines --prune     # + удалить то, чего нет в json
docker-compose exec bot python -m scripts.import_deadlines --prune --force-prune   # + даже с отметками студентов
docker-compose exec postgres psql -U mnad_bot -d mnad_schedule -c "select version_num from alembic_version"   # версия БД
docker-compose run --rm postgres-migrate alembic downgrade -1          # откат миграции
```

## Тест рассылки на дату

Уходит реальное сообщение всем, у кого включены «Дедлайны».
```bash
docker-compose exec -T bot python - <<'PY'
import asyncio, os, datetime
from telegram import Bot
from bot.services.scheduler import send_deadline_digest
async def main():
    async with Bot(os.environ["BOT_TOKEN"]) as b:
        print(await send_deadline_digest(b, datetime.date(2026, 10, 1)))
asyncio.run(main())
PY
```

## Объявление «📣 Новое в боте»

Уходит только тем, у кого включены «Новости бота». `\n` — перенос строки, жирным одно слово, без эмодзи.
```bash
docker-compose exec bot python -m scripts.announce --text "В разделе «Дедлайны» появилась <b>ВКР</b>:\nвсе этапы и сроки в одном месте." --button deadlines --dry-run
docker-compose exec bot python -m scripts.announce --text "..." --button deadlines   # отправить
```
`--button` необязателен: `deadlines` / `schedule` / `notify` / `progress` / `mysubj` / `feedback`. `--subject` — только тем, кому виден предмет. `--news-only` — только тем, у кого из уведомлений включены одни новости. `--title` — свой заголовок вместо «📣 Новое в боте». `--silent` — без звука.

## Участники бота

```bash
./scripts/users.sh              # сводка + список (q — выход из списка)
./scripts/users.sh summary      # только сводка: всего, вериф, кто что включил
./scripts/users.sh csv > users.csv   # список в CSV для Excel
```
`вериф = f` — вышел через «🚪 Выйти»: запись и настройки сохраняются, но ему ничего не приходит.
История переключений уведомлений: `docker-compose logs bot | grep "NOTIFY] toggle"`.

## Обратная связь «💬»

Обращения приходят в группу `-5024604118` (зашито в `bot/services/feedback.py`, `DEFAULT_CHAT_ID`; бот должен быть в группе).
Другой чат или выключить — в `.env`, затем перечитать:
```bash
FEEDBACK_CHAT_ID=-100…        # другой чат (группа стала супергруппой — id сменится на -100…)
FEEDBACK_CHAT_ID=off          # выключить раздел
docker-compose up -d --force-recreate bot
```
- Ответить студенту — reply на сообщение «💬 Обращение №N». Доставлено — реакция 👍 (или «✓ доставлено»).
- Все обращения: `docker-compose exec postgres psql -U mnad_bot -d mnad_schedule -c "select id, created_at, context, answered_at from feedback order by id desc limit 20"`
