# Деплой

## Сервер

Временно проект живёт на VPS проекта insomniabus (sweb, `195.208.60.51`, Ubuntu 26.04, 1 vCPU, 2 ГБ). insomniabus при этом не трогаем: у нас свой пользователь, своя папка, свой сервис и свой сайт в nginx.

| Что | Где |
|---|---|
| Код | `/opt/fatalastromap` (git clone этого репозитория) |
| База | `/opt/fatalastromap/data/fatalastromap.db` |
| База IP→город | `/opt/fatalastromap/data/geoip.mmdb` (DB-IP Lite), обновляется 3-го числа cron-ом `/etc/cron.d/fatalastromap-geoip`, сервис подхватывает файл без перезапуска |
| Настройки | `/opt/fatalastromap/.env` (образец — `.env.example`) |
| Сервис | `fatalastromap.service`, порт 8092, пользователь `fatalastromap` |
| nginx | `/etc/nginx/sites-available/fatalastromap` из `deploy/nginx.conf` |
| Домен | fatalastromap.online и www, A-записи в DNS sweb → `195.208.60.51` |
| SSL | Let's Encrypt через certbot, продлевается `certbot.timer` |

## Обычная выкладка

```bash
git push                      # с компьютера
ssh root@195.208.60.51 "cd /opt/fatalastromap && bash deploy/deploy.sh"
```

`deploy.sh` подтягивает `main`, ставит зависимости, применяет миграции, проверяет контент и перезапускает сервис, если он был запущен. В конце проверяет `/api/health`.

## Первичная установка (уже сделана 2026-12-21)

```bash
useradd --system --home /opt/fatalastromap --shell /usr/sbin/nologin fatalastromap
git clone https://github.com/Nightdamn/fatalastromap.git /opt/fatalastromap
git config --global --add safe.directory /opt/fatalastromap   # репо принадлежит fatalastromap, деплой идёт от root
cd /opt/fatalastromap
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # pysweph собирается из исходников
cp .env.example .env && mkdir -p data
chown -R fatalastromap:fatalastromap /opt/fatalastromap
sudo -u fatalastromap bash -c "set -a; . ./.env; set +a; .venv/bin/python -m app.cli import-cities"
sudo -u fatalastromap bash -c "set -a; . ./.env; set +a; .venv/bin/python -m app.cli import-geoip"
echo '0 5 3 * * fatalastromap cd /opt/fatalastromap && set -a && . ./.env && set +a && .venv/bin/python -m app.cli import-geoip >/dev/null 2>&1' > /etc/cron.d/fatalastromap-geoip   # база IP раз в месяц
cp deploy/fatalastromap.service /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now fatalastromap
certbot certonly --nginx -d fatalastromap.online -d www.fatalastromap.online   # до установки нашего конфига
cp deploy/nginx.conf /etc/nginx/sites-available/fatalastromap
ln -s /etc/nginx/sites-available/fatalastromap /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```

## Переезд

Когда проект уедет на свою инфраструктуру, нужно скопировать `data/fatalastromap.db` и `.env`, повторить первичную установку и переключить A-записи домена.
