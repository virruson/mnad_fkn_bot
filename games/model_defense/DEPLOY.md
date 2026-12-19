# Как опубликовать «Оборону модели» по HTTPS

Nginx и Certbot работают внутри контейнера игры. На VPS нужен Docker Compose. DNS настраивается один раз, сертификат выпускается и продлевается автоматически. Docker хранит сертификат в томе `certificates` между обновлениями игры. Настройки читаются из общего `.env` в корне репозитория. В контейнер игры передаются только ее домен и контактная почта.

## Как обновить игру после первого запуска

Запушьте изменения игры с Mac в `main`. Затем на VPS выполните:

```bash
cd /home/virruson/mnad_bot/mnad_fkn_bot
git pull --ff-only origin main && sh games/model_defense/compose.sh up -d --build game
```

В образ попадают файлы из `games/model_defense/web/`. Команда обновляет только игровое приложение. Для первой публикации выполните следующие шаги.

## 1. Проверьте VPS и настройте DNS

Подключитесь к VPS. Проверьте, что порты 80 и 8443 свободны.

```bash
ssh VPS_USER@VPS_IP
docker compose version
sudo ss -ltnp '( sport = :80 or sport = :8443 )'
```

На этом VPS порт 443 занят Amnezia Xray. HTTPS игры доступен на внешнем порту 8443, который Docker направляет на порт 443 внутри контейнера. Amnezia продолжает использовать свой порт. Если 80 или 8443 уже занят на хосте, выясните, каким сервисом, перед запуском игры.

Зарегистрируйте свободное имя в [DuckDNS](https://www.duckdns.org/) и укажите публичный IPv4 VPS. На Mac проверьте, что DNS уже возвращает этот IP. В командах ниже замените `mnad-defense.duckdns.org` на свое имя. При настройке только IPv4 оставьте запись IPv6 пустой.

```bash
dig +short A mnad-defense.duckdns.org
dig +short AAAA mnad-defense.duckdns.org
```

Убедитесь, что входящие TCP 80 и 8443 разрешены в правилах VPS и у провайдера. Проверка Let's Encrypt через HTTP-01 использует порт 80, а обычные HTTP-запросы перенаправляются на HTTPS с портом 8443. [Проверка домена в Let's Encrypt](https://letsencrypt.org/docs/challenge-types/)

## 2. Первый запуск контейнера

На Mac из корня репозитория выполните `node --test tests/test_model_defense.mjs` и запушьте изменения. На VPS обновите клон и откройте существующий `.env` в корне репозитория.

```bash
cd /home/virruson/mnad_bot/mnad_fkn_bot
git pull --ff-only origin main
nano .env
```

Добавьте в этот файл домен без порта и контактную почту для Let's Encrypt. [Шаблон](.env.example) содержит имена переменных игры. Остальные строки общего `.env` сохраните.

```dotenv
MODEL_DEFENSE_DOMAIN=mnad-defense.duckdns.org
MODEL_DEFENSE_EMAIL=you@example.org
```

Из корня репозитория соберите и запустите контейнер. При первом запуске Certbot запросит сертификат. После выпуска Nginx начнет принимать HTTPS. Если выпуск не удался, причину можно посмотреть в логах.

```bash
sh games/model_defense/compose.sh up -d --build game
sh games/model_defense/compose.sh logs --tail=80 game
```

## 3. Проверьте HTTPS и сертификат

На Mac или телефоне откройте публичный HTTPS-адрес с `:8443` и пройдите уровень. Можно дополнительно проверить, что страница и модули возвращают `200`, а `.mjs` имеет `Content-Type: text/javascript`.

```bash
curl -fsSI https://mnad-defense.duckdns.org:8443/
curl -fsSI https://mnad-defense.duckdns.org:8443/app.mjs
curl -fsSI https://mnad-defense.duckdns.org:8443/level.mjs
```

На VPS из корня репозитория можно проверить цепочку продления в тестовой среде Let's Encrypt.

```bash
sh games/model_defense/compose.sh exec -T game certbot renew --dry-run
```

Если сертификат не выпускается, перепроверьте DNS и доступность порта 80 извне. В рабочем режиме Certbot проверяет необходимость продления дважды в день и после успешного продления перечитывает конфигурацию Nginx. Сохраняйте Docker-том с сертификатами при обновлении. [Документация Certbot](https://eff-certbot.readthedocs.io/en/stable/using.html)

## 4. Подключите игру к тестовому боту

Используйте [инструкцию тестового запуска](TESTING.md). Для тестового бота задайте адрес игры перед запуском. Рабочий токен бота и тестовый токен должны принадлежать разным ботам.

```bash
export MODEL_DEFENSE_URL='https://mnad-defense.duckdns.org:8443/'
```

| Что проверить в Telegram | Ожидается |
| --- | --- |
| Личное меню после входа | Видна кнопка «🛡 Оборона модели». Она открывает игру внутри Telegram |
| Полный уровень на телефоне | Старт, три волны, ангар, итог и возврат в бот работают |
| Игра недоступна | Остановите только `game` через Compose-файл игры. В тестовом боте `/start`, расписание и дедлайны открываются, ошибку показывает только окно игры |
| После восстановления | Запустите `game` снова и убедитесь, что та же кнопка открывает уровень |

```bash
cd /home/virruson/mnad_bot/mnad_fkn_bot
sh games/model_defense/compose.sh stop game
# проверьте тестового бота, затем восстановите доступ к игре
sh games/model_defense/compose.sh start game
```

## 5. Включите кнопку в основном боте после проверки

Этот шаг нужен, только если решили включить игру для студентов. Убедитесь, что на сервере уже развернута версия кода бота с поддержкой `MODEL_DEFENSE_URL`. Если развернута старая версия, сначала согласуйте выпуск кода бота и проверьте ее с отключенной игрой.

В том же корневом `.env` задайте `MODEL_DEFENSE_URL=https://mnad-defense.duckdns.org:8443/`. Другие настройки оставьте как есть. Из корня репозитория пересоздайте только контейнер **бота**. Обычный `restart` переменные контейнера не обновляет. При пересоздании бот кратковременно переподключится к Telegram. [Документация Docker Compose](https://docs.docker.com/reference/cli/docker/compose/restart/)

```bash
unset MODEL_DEFENSE_URL
docker compose config --quiet
docker compose up -d --no-deps --force-recreate --no-build bot
docker compose ps bot
```

Откройте `/start`, проверьте игру и основные разделы. `--no-build` рассчитан на уже подготовленный образ или на текущую схему с кодом бота, смонтированным в контейнер. Для проверки или включения игры миграции и общий скрипт `scripts/deploy.sh` не нужны.

**Быстрое отключение.** В `.env` проекта бота задайте `MODEL_DEFENSE_URL=` и повторите команды из этого шага. После `/start` кнопка должна исчезнуть. Чтобы закрыть прямой HTTPS-доступ к порталу игры, отдельно остановите `game` из его Compose-проекта. Когда открыт рабочий адрес, добавьте его в [паспорт](PASSPORT.md).
