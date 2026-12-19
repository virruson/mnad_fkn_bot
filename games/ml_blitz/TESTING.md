# Проверка «МНАД Блиц»

## Игра в браузере

Из корня репозитория запустите сервер только для каталога игры и откройте [http://127.0.0.1:8765/](http://127.0.0.1:8765/).

```bash
python3 -m http.server 8765 --bind 127.0.0.1 --directory games/ml_blitz/web
```

Игровые сценарии также можно проверить командой `node tests/test_ml_blitz_web.cjs` из корня проекта.

Пройдите раунд, проверьте правильный и неправильный ответы, повторную игру и сброс счета. В инструментах разработчика включите эмуляцию ширины 320 и 390 px и переключите светлую и темную темы. Чтобы проверить экран ошибки, заблокируйте запрос к `questions.json`, перезагрузите страницу, снимите блокировку и нажмите «Повторить».

## Бот на Mac с отдельной базой

Понадобятся Python 3.11 или 3.12, запущенный Docker Desktop и новый токен от [@BotFather](https://t.me/BotFather) через `/newbot`. Отправьте команды ниже в терминале zsh из корня проекта. Они копируют текущий код и учебные данные во временный каталог. PostgreSQL запускается на порту 55432 с отдельной пустой базой.

```bash
mnad_test_dir=$(mktemp -d /tmp/mnad-blitz.XXXXXX)
cp -R bot tests "$mnad_test_dir/"
cp requirements.txt bot/utils/alembic.ini "$mnad_test_dir/"
mkdir "$mnad_test_dir/scripts"
cp scripts/import_schedule.py scripts/import_deadlines.py scripts/deadlines.json \
  scripts/schedule_5module_parsed.jsonl scripts/schedule_6module_parsed.jsonl "$mnad_test_dir/scripts/"
cd "$mnad_test_dir"
ln -s bot/migrations migrations

python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
docker run --rm -d --name mnad-blitz-pg -p 127.0.0.1:55432:5432 \
  -e POSTGRES_USER=mnad_test -e POSTGRES_PASSWORD=mnad_test -e POSTGRES_DB=mnad_test \
  postgres:15-alpine
export DATABASE_URL=postgresql://mnad_test:mnad_test@127.0.0.1:55432/mnad_test
docker exec mnad-blitz-pg pg_isready -h 127.0.0.1 -U mnad_test -d mnad_test
```

Когда `pg_isready` вернет `accepting connections`, подготовьте данные. Если установлен Python 3.12, используйте его при создании `.venv`.

```bash
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m scripts.import_schedule scripts/schedule_5module_parsed.jsonl
.venv/bin/python -m scripts.import_schedule scripts/schedule_6module_parsed.jsonl
.venv/bin/python -m scripts.import_deadlines
.venv/bin/python -m unittest -v tests.test_ml_blitz_menu
```

Введите токен тестового бота после команды `read` и нажмите Enter. Ввод скрыт. Проверка почты работает с адресом `student@example.test`: одноразовый код появляется в терминале вместо отправки письма. Чтобы проверить обратную связь, пригласите этого бота в отдельную тестовую группу и укажите ее ID в `FEEDBACK_CHAT_ID`. Значение `off` выключает раздел.

```bash
unset BOT_TOKEN
read -rs 'BOT_TOKEN?Токен нового тестового бота: '
export BOT_TOKEN
export ALLOWED_DOMAINS=example.test FEEDBACK_CHAT_ID=off ML_BLITZ_URL=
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

В личном чате с новым ботом сделайте `/start`, авторизуйтесь и проверьте расписание, дедлайны, прогресс, архив модуля, выбор предметов, переключатели уведомлений, обратную связь при настроенной тестовой группе и выход. Для проверки планирования напоминаний используйте тестового пользователя и занятие в тестовой БД. Бот должен поставить напоминание за 15 минут по Москве. После подтверждения уведомления кнопка «OK • Открыть меню» должна вернуть главное меню.

## Mini App внутри Telegram

В обычном Telegram кнопке Mini App нужен публичный **HTTPS-адрес**. Можно использовать отдельный тестовый поддомен или временный [Cloudflare Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) к серверу из первого раздела. Туннель публикует только файлы игры. Процесс тестового бота и PostgreSQL работают на Mac.

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

Откройте выданный адрес `https://…trycloudflare.com/` и убедитесь, что приложение загрузилось в браузере. Остановите процесс бота через Ctrl+C и запустите снова из временного каталога в том же терминале, подставив адрес из вывода Cloudflare.

```bash
export ML_BLITZ_URL='https://ПОДСТАВЬТЕ-АДРЕС.trycloudflare.com/'
.venv/bin/python run_test_bot.py
```

В Telegram на телефоне повторите `/start`, нажмите «🎮 Игра», пройдите раунд и проверьте «Вернуться в бот». Затем остановите локальный сервер игры и снова откройте окно. Вернитесь в чат и повторите проверки учебных разделов. Для выключения игры установите `export ML_BLITZ_URL=`, перезапустите тестовый процесс и проверьте меню после `/start`.

У Telegram также есть [отдельная тестовая сеть](https://core.telegram.org/bots/webapps#testing-mini-apps) со своими аккаунтами, BotFather и Bot API. Локальный запуск выше использует отдельного бота в обычном Telegram и подходит для проверки в повседневном клиенте.

В конце остановите бот, сервер игры и туннель через Ctrl+C, затем выполните `docker stop mnad-blitz-pg` и `unset BOT_TOKEN` в терминале тестового бота.

## Публикация на VPS после поручения

Подготовьте отдельный поддомен DuckDNS с IP VPS. Скопируйте содержимое `games/ml_blitz/web/` в `/var/www/mnad-blitz/web/`. Для Nginx добавьте отдельный виртуальный хост, подставив выделенный домен.

```nginx
server {
    listen 80;
    server_name mnad-blitz-example.duckdns.org;
    root /var/www/mnad-blitz/web;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

Проверьте конфигурацию до перечитывания и выпустите сертификат Let's Encrypt. Проверьте страницу и JSON через HTTPS. Для другого веб-сервера потребуется эквивалентный виртуальный хост.

```bash
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d mnad-blitz-example.duckdns.org
sudo nginx -t
curl -fsS https://mnad-blitz-example.duckdns.org/ -o /dev/null
curl -fsS https://mnad-blitz-example.duckdns.org/questions.json | python3 -m json.tool >/dev/null
```

После указания на выпуск примените новый код с пустым `ML_BLITZ_URL=` в `.env`. В текущем Compose код бота смонтирован из `./bot`. Чтобы применить настройку, пересоздайте только контейнер бота из имеющегося образа.

```bash
unset ML_BLITZ_URL
docker compose up -d --no-deps --force-recreate --no-build bot
docker compose logs --tail=50 bot
```

Проверьте обычное меню. Затем впишите HTTPS-адрес в `.env` и повторите команду пересоздания, проверьте игру и основные разделы. Для отключения верните пустое значение и снова пересоздайте только `bot`. При регрессии с пустым значением верните предыдущий рабочий код бота и пересоздайте сервис. В окружениях с Compose V1 используется `docker-compose` вместо `docker compose`.
