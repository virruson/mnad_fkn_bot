# Оборона модели. Тестовый запуск

## Игра в браузере

Из корня репозитория запустите сервер и откройте [http://127.0.0.1:8766/](http://127.0.0.1:8766/).

```bash
python3 -m http.server 8766 --bind 127.0.0.1 --directory games/model_defense/web
```

Автотесты игры и квиза запускаются из корня проекта в отдельном терминале.

```bash
node --test tests/test_model_defense.mjs
node tests/test_ml_blitz_web.cjs
```

| Проверка в браузере | Действия |
| --- | --- |
| Размеры | Откройте при 320×640 и 390×780. Повторите на коротком экране, с увеличенным текстом и уменьшенным движением. Сравните с [согласованными макетами](../../docs/ui_model_defense.md) |
| Ангар | Выберите две карточки, нажмите третью и убедитесь, что пара сохранилась. Снимите отметку, замените одну карточку, затем дважды нажмите «Обучить модель» |
| Пауза | Нажмите «Пауза» во время полета, откройте правила и вернитесь. Сверните вкладку во время следующего полета. После возврата нажмите «Продолжить» и проверьте кадр и счет |
| Выстрел | Проверьте перехват слева в первой волне и справа в третьей. Башня должна повернуться к кораблю, а красный луч выйти из ствола и попасть в цель |
| Загрузка | В инструментах разработчика заблокируйте `level.mjs*`, обновите страницу и проверьте экран ошибки. Снимите блокировку и нажмите «Повторить» |
| Итог | Проверьте два прорыва подряд с парой из знакомых примеров. После урона сначала видны `0 / 3` на арене, затем итог. «Еще раз» возвращает старт с `3 / 3` и `0` |

## Изолированный тестовый бот на Mac

Понадобятся Python 3.11 или 3.12, Docker Desktop и токен нового тестового бота от [@BotFather](https://t.me/BotFather). Команды для zsh из корня проекта копируют код и учебные данные во временный каталог. Используется пустая PostgreSQL на порту 55433. Код входа для `student@example.test` выводится в терминал.

```bash
model_test_dir=$(mktemp -d /tmp/model-defense.XXXXXX)
cp -R bot tests "$model_test_dir/"
cp requirements.txt bot/utils/alembic.ini "$model_test_dir/"
mkdir "$model_test_dir/scripts"
cp scripts/import_schedule.py scripts/import_deadlines.py scripts/deadlines.json \
  scripts/schedule_5module_parsed.jsonl scripts/schedule_6module_parsed.jsonl "$model_test_dir/scripts/"
cd "$model_test_dir"
ln -s bot/migrations migrations
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
docker run --rm -d --name mnad-defense-pg -p 127.0.0.1:55433:5432 \
  -e POSTGRES_USER=mnad_test -e POSTGRES_PASSWORD=mnad_test -e POSTGRES_DB=mnad_test \
  postgres:15-alpine
export DATABASE_URL=postgresql://mnad_test:mnad_test@127.0.0.1:55433/mnad_test
docker exec mnad-defense-pg pg_isready -h 127.0.0.1 -U mnad_test -d mnad_test
```

После `accepting connections` выполните миграции тестовой базы, загрузите данные и прогоните проверки меню.

```bash
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m scripts.import_schedule scripts/schedule_5module_parsed.jsonl
.venv/bin/python -m scripts.import_schedule scripts/schedule_6module_parsed.jsonl
.venv/bin/python -m scripts.import_deadlines
.venv/bin/python -m unittest -v tests.test_ml_blitz_menu
```

Введите тестовый токен по запросу в терминале. Для первого прогона обе игры выключены.

```bash
unset BOT_TOKEN
read -rs 'BOT_TOKEN?Токен нового тестового бота: '
export BOT_TOKEN
export ALLOWED_DOMAINS=example.test FEEDBACK_CHAT_ID=off MODEL_DEFENSE_URL= ML_BLITZ_URL=
cat > run_test_bot.py <<'PY'
import runpy
from unittest.mock import patch

from bot.services.auth_service import AuthService

def show_code(_service, recipient, code):
    if recipient != 'student@example.test':
        return False
    print(f'Код для {recipient}: {code}', flush=True)
    return True

with patch.object(AuthService, 'send_verification_email', show_code):
    runpy.run_module('bot.main', run_name='__main__')
PY
.venv/bin/python run_test_bot.py
```

## Mini App в Telegram

Для входа из Telegram используйте согласованный тестовый HTTPS. Чтобы проверить две кнопки одновременно, отдайте с тестового веб-сервера каталоги `games/model_defense/web/` и `games/ml_blitz/web/` по отдельным путям. Остановите тестовый процесс бота через Ctrl+C. Подставьте ваши HTTPS-адреса в том же терминале и запустите процесс снова.

```bash
export MODEL_DEFENSE_URL='https://test.example.org/defense/'
export ML_BLITZ_URL='https://test.example.org/blitz/'
.venv/bin/python run_test_bot.py
```

| Проверка на тестовом боте | Ожидается |
| --- | --- |
| Вход, выход и меню | После авторизации в личном чате обе игры видны после учебных разделов. «🎮 Игра» выше «🛡 Оборона модели». В группе и после выхода игрового пункта нет |
| Основные функции | Открываются расписание, дедлайны, прогресс и уведомления. Из кнопок возврата и `reminder_ok` виден тот же набор пунктов меню |
| Телефон | Пройдите уровень, сверните Mini App во время полета и проверьте продолжение с того же кадра. Проверьте безопасные зоны, увеличение текста, VoiceOver или TalkBack и кнопку «Вернуться в бот». Запишите модель устройства и версию Telegram |
| Сбой страницы | Сделайте только тестовую статику «Обороны модели» недоступной, откройте ее из Telegram, закройте окно и проверьте учебные разделы и «МНАД Блиц» |
| Выключение | Перезапустите тестовый процесс с пустым `MODEL_DEFENSE_URL`. После `/start` учебные разделы и «🎮 Игра» доступны |

Если согласована ссылка для отправки игроками, впишите ее HTTPS-адрес в `content` метатега `share-url` в тестовой копии `index.html`. Нажмите «Поделиться» на итоге, откройте выбор чата и закройте его. Итог должен остаться открыт. С пустым значением отображается «Ссылка появится после запуска».

Для проверки отключения в тестовом процессе остановите его через Ctrl+C и выполните:

```bash
export MODEL_DEFENSE_URL=
.venv/bin/python run_test_bot.py
```

Если тестовый бот использует отдельный Compose-проект, очистите `MODEL_DEFENSE_URL` в его `.env` и из его каталога пересоздайте только тестовый сервис.

```bash
unset MODEL_DEFENSE_URL
docker compose up -d --no-deps --force-recreate --no-build bot
```

Остановите тестовый процесс и сервер статики через Ctrl+C в соответствующих терминалах. Остановите изолированную базу и очистите переменные тестового терминала.

```bash
docker stop mnad-defense-pg
unset BOT_TOKEN MODEL_DEFENSE_URL ML_BLITZ_URL DATABASE_URL ALLOWED_DOMAINS FEEDBACK_CHAT_ID
```

## Результаты локальной проверки

| Пара | Прочность | Свои прошли | Итог |
| --- | --- | --- | --- |
| Синий враг + красный свой | 2 / 3 | 6 | База устояла |
| Синий враг + красный враг | 2 / 3 | 3 | База устояла |
| Синий враг + синий свой | 2 / 3 | 3 | База устояла |
| Красный свой + красный враг | 0 / 3 | 6 | База потеряна |
| Красный свой + синий свой | 0 / 3 | 6 | База потеряна |
| Красный враг + синий свой | 0 / 3 | 3 | База потеряна |

В Node.js прошли 15 тестов: все 12 порядков пары, ограничение выбора и двойное обучение, пауза и повтор. Для каждой пары проверена последовательность событий, в том числе два отдельных прорыва при поражении. Проверка HTML/CSS в браузере, новые тесты Telegram-меню и проход на тестовом боте переданы пользователю для запуска. Автоматический доступ к Safari отклонен. Проверка сетевого сбоя и системных зон телефона остается в плане выше.
