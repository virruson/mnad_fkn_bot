# Как опубликовать «Оборону модели» по HTTPS

Порядок такой: опубликовать игру на VPS, проверить ее по HTTPS, подключить к тестовому боту и только потом включить кнопку в основном боте. Все команды ниже запускаете вы. Пример рассчитан на VPS с Ubuntu или Debian, Docker Compose и хостовым Nginx. Если порты 80 и 443 уже обслуживает Caddy, Traefik или контейнерный прокси, добавьте домен игры в него. Второму прокси те же порты передавать нельзя.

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

## 2. Загрузите файлы и запустите отдельный контейнер

На Mac из корня репозитория запустите проверки и скопируйте только статику игры. SSH-токены, `.env`, код бота и паспорт в каталог сайта не копируются.

```bash
node --test tests/test_model_defense.mjs
ssh VPS_USER@VPS_IP 'mkdir -p ~/model-defense'
scp -r games/model_defense/web VPS_USER@VPS_IP:~/model-defense/
```

На VPS выполните `cd ~/model-defense`. Сохраните там `compose.yaml` со следующим содержимым. Это отдельный Compose-проект, поэтому в нем только один сервис.

```yaml
name: mnad-model-defense
services:
  game:
    image: nginx:stable-alpine
    restart: unless-stopped
    ports:
      - '127.0.0.1:8086:80'
    volumes:
      - ./web:/usr/share/nginx/html:ro
      - ./nginx-game.conf:/etc/nginx/conf.d/default.conf:ro
```

Там же сохраните `nginx-game.conf`. Правило для `.mjs` нужно, чтобы браузер получил модули игры с корректным `Content-Type`.

```nginx
server {
    listen 80;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }

    location ~ \.mjs$ {
        types { text/javascript mjs; }
        try_files $uri =404;
    }
}
```

Запустите и проверьте контейнер из `~/model-defense`.

```bash
docker compose config --quiet
docker compose up -d game
docker compose exec -T game nginx -t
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

Создайте отдельный файл `/etc/nginx/sites-available/model-defense.conf`. Подставьте имя своего поддомена. Существующие блоки Nginx оставьте как есть.

```nginx
server {
    listen 80;
    server_name mnad-defense.duckdns.org;

    location / {
        proxy_pass http://127.0.0.1:8086;
        proxy_set_header Host $host;
    }
}
```

Для первого подключения создайте ссылку один раз. После успешной проверки конфигурации перечитайте ее. Откройте HTTP-адрес с Mac или телефона. Выпускайте сертификат, когда домен по HTTP уже показывает игру.

```bash
sudo ln -s /etc/nginx/sites-available/model-defense.conf /etc/nginx/sites-enabled/model-defense.conf
sudo nginx -t && sudo systemctl reload nginx
```

На VPS выпустите и установите сертификат для поддомена. Certbot запросит контактные данные и добавит HTTPS с перенаправлением с HTTP.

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
| Игра недоступна | В отдельном каталоге `~/model-defense` остановите только `game`. В тестовом боте `/start`, расписание и дедлайны открываются, ошибку показывает только окно игры |
| После восстановления | Запустите `game` снова и убедитесь, что та же кнопка открывает уровень |

```bash
cd ~/model-defense
docker compose stop game
# проверьте тестового бота, затем восстановите доступ к игре
docker compose start game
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
