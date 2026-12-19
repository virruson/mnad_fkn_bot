# Как опубликовать «Оборону модели» по HTTPS

## Коротко. Как обновить игру после настройки HTTPS

Запушьте изменения игры с Mac в `main`. Затем на VPS выполните:

```bash
cd /home/virruson/mnad_bot/mnad_fkn_bot
git pull --ff-only origin main && docker compose -f games/model_defense/compose.yaml up -d --force-recreate game
```

Игра берет файлы из `games/model_defense/web/` в этом клоне. Команда пересоздает только игровой контейнер. Для первой публикации настройте домен и HTTPS по шагам ниже.

Пример рассчитан на VPS с Ubuntu или Debian, Docker Compose и хостовым Nginx. Если порты 80 и 443 уже обслуживает Caddy, Traefik или контейнерный прокси, добавьте домен игры в него. Второму прокси те же порты передавать нельзя.

В примерах замените `VPS_USER`, `VPS_IP` и `mnad-defense.duckdns.org` на свой SSH-логин, публичный IPv4 и реально зарегистрированный поддомен. Внутренний порт игры `8086` можно заменить, если он занят. В этом случае поменяйте его и в Compose, и в конфигурации прокси.

## 1. Проверьте VPS и настройте DNS

Подключитесь к VPS. Посмотрите, какая ОС установлена и кто слушает порты.

```bash
ssh VPS_USER@VPS_IP
cat /etc/os-release
docker compose version
sudo ss -ltnp '( sport = :80 or sport = :443 or sport = :8086 )'
```

Зарегистрируйте свободное имя в [DuckDNS](https://www.duckdns.org/) и укажите публичный IPv4 VPS. Покупать домен не требуется. На Mac проверьте, что DNS уже возвращает этот IP. Если у домена есть запись IPv6, она тоже должна вести на ваш сервер и работать. При настройке только IPv4 оставьте запись IPv6 пустой.

```bash
dig +short A mnad-defense.duckdns.org
dig +short AAAA mnad-defense.duckdns.org
```

Убедитесь, что входящие TCP 80 и 443 разрешены в правилах VPS и у провайдера. Проверка Let's Encrypt через HTTP-01 использует порт 80, а игра по HTTPS открывается на 443. Порт 8086 нужен только локальному прокси на VPS. [Проверка домена в Let's Encrypt](https://letsencrypt.org/docs/challenge-types/)

## 2. Обновите клон и запустите контейнер

На Mac из корня репозитория запустите `node --test tests/test_model_defense.mjs` и запушьте проверенные изменения. На VPS выполните короткие команды из начала инструкции. [Compose](compose.yaml) и [конфигурация контейнера](nginx-game.conf) уже лежат рядом с игрой. Веб-сервер видит только каталог `web/`.

Проверьте контейнер и статику на VPS из корня репозитория.

```bash
docker compose -f games/model_defense/compose.yaml exec -T game nginx -t
curl -fsSI http://127.0.0.1:8086/
curl -fsSI http://127.0.0.1:8086/app.mjs
curl -fsSI http://127.0.0.1:8086/level.mjs
```

Все три запроса должны вернуть `200`. Для `.mjs` ожидается `Content-Type: text/javascript`. [Публикация порта Docker](https://docs.docker.com/engine/network/port-publishing/) · [Требования к JS-модулям](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules)

## 3. Подключите домен и выпустите сертификат

Если на хосте уже есть Nginx, используйте его. Если веб-прокси отсутствует и порты 80 и 443 свободны, установите Nginx. Для Ubuntu/Debian с пакетным Certbot подходят команды ниже. При уже установленном Certbot используйте его текущий способ установки и проверьте наличие плагина командой `sudo certbot plugins`.

```bash
sudo apt update
sudo apt install nginx certbot python3-certbot-nginx
```

При первом подключении скопируйте [готовый шаблон](nginx-vps.conf.example) в конфигурацию хостового Nginx и замените `server_name` на свой поддомен. Выполните эти команды из корня репозитория, если `/etc/nginx/sites-available/model-defense.conf` и ссылка на него еще не созданы. После выпуска сертификата Certbot изменит этот файл на сервере, поэтому при обновлении игры повторно копировать шаблон не нужно.

```bash
sudo install -m 0644 games/model_defense/nginx-vps.conf.example /etc/nginx/sites-available/model-defense.conf
sudoedit /etc/nginx/sites-available/model-defense.conf
sudo ln -s /etc/nginx/sites-available/model-defense.conf /etc/nginx/sites-enabled/model-defense.conf
sudo nginx -t && sudo systemctl reload nginx
```

Откройте HTTP-адрес с Mac или телефона. Когда домен по HTTP показывает игру, выпустите сертификат на VPS. Certbot запросит контактные данные и добавит HTTPS с перенаправлением с HTTP.

```bash
sudo certbot --nginx --redirect -d mnad-defense.duckdns.org
sudo nginx -t
sudo certbot renew --cert-name mnad-defense.duckdns.org --dry-run
```

С Mac проверьте публичный HTTPS-адрес. Команды проверяют сертификат обычным способом. Откройте страницу в браузере и пройдите уровень.

```bash
curl -fsSI https://mnad-defense.duckdns.org/
curl -fsSI https://mnad-defense.duckdns.org/app.mjs
curl -fsSI https://mnad-defense.duckdns.org/level.mjs
```

Если видите `502`, проверьте контейнер и запрос на `127.0.0.1:8086`. Если страница открывается, но игра зависает на загрузке, перепроверьте оба `.mjs` и их `Content-Type`. Если сертификат не выпускается, сначала перепроверьте DNS и доступность порта 80 снаружи. [Certbot для Nginx](https://certbot.eff.org/instructions?os=snap&ws=nginx)

## 4. Подключите игру к тестовому боту

Используйте [инструкцию тестового запуска](TESTING.md). Для тестового бота задайте адрес игры перед запуском. Рабочий токен бота и тестовый токен должны принадлежать разным ботам.

```bash
export MODEL_DEFENSE_URL='https://mnad-defense.duckdns.org/'
```

| Что проверить в Telegram | Ожидается |
| --- | --- |
| Личное меню после входа | Видна кнопка «🛡 Оборона модели». Она открывает игру внутри Telegram |
| Полный уровень на телефоне | Старт, три волны, ангар, итог и возврат в бот работают |
| Игра недоступна | Остановите только `game` через Compose-файл игры. В тестовом боте `/start`, расписание и дедлайны открываются, ошибку показывает только окно игры |
| После восстановления | Запустите `game` снова и убедитесь, что та же кнопка открывает уровень |

```bash
cd /home/virruson/mnad_bot/mnad_fkn_bot
docker compose -f games/model_defense/compose.yaml stop game
# проверьте тестового бота, затем восстановите доступ к игре
docker compose -f games/model_defense/compose.yaml start game
```

## 5. Включите кнопку в основном боте после проверки

Этот шаг нужен, только если решили включить игру для студентов. Убедитесь, что на сервере уже развернута версия кода бота с поддержкой `MODEL_DEFENSE_URL`. Если развернута старая версия, сначала согласуйте выпуск кода бота и проверьте ее с отключенной игрой.

В `.env` **основного проекта бота**, а не игры, задайте `MODEL_DEFENSE_URL=https://mnad-defense.duckdns.org/`. Другие настройки оставьте как есть. Из каталога Compose **бота** пересоздайте только его контейнер. Обычный `restart` переменные контейнера не обновляет. При пересоздании бот кратковременно переподключится к Telegram. [Документация Docker Compose](https://docs.docker.com/reference/cli/docker/compose/restart/)

```bash
unset MODEL_DEFENSE_URL
docker compose config --quiet
docker compose up -d --no-deps --force-recreate --no-build bot
docker compose ps bot
```

Откройте `/start`, проверьте игру и основные разделы. `--no-build` рассчитан на уже подготовленный образ или на текущую схему с кодом бота, смонтированным в контейнер. Для проверки или включения игры миграции и общий скрипт `scripts/deploy.sh` не нужны.

**Быстрое отключение.** В `.env` проекта бота задайте `MODEL_DEFENSE_URL=` и повторите команды из этого шага. После `/start` кнопка должна исчезнуть. Чтобы закрыть прямой HTTPS-доступ к порталу игры, отдельно остановите `game` из его Compose-проекта. Когда открыт рабочий адрес, добавьте его в [паспорт](PASSPORT.md).
