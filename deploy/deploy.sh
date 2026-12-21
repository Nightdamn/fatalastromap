#!/usr/bin/env bash
# Деплой на сервере: cd /opt/fatalastromap && bash deploy/deploy.sh
# Сервис перезапускается, только если он был запущен.
set -euo pipefail
cd /opt/fatalastromap
git fetch --quiet origin main
git reset --hard origin/main
.venv/bin/pip install -q -r requirements.txt
sudo -u fatalastromap bash -c "set -a; . ./.env; set +a; .venv/bin/python -m app.migrate"
sudo -u fatalastromap bash -c "set -a; . ./.env; set +a; .venv/bin/python -m app.cli check-content"
chown -R fatalastromap:fatalastromap /opt/fatalastromap/data
if systemctl is-active --quiet fatalastromap; then systemctl restart fatalastromap; fi
sleep 2
curl -fsS http://127.0.0.1:8092/api/health >/dev/null && echo "port 8092 ok"
echo "deployed $(git rev-parse --short HEAD)"
