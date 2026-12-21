"""Служебные команды: python -m app.cli <команда>

  import-cities   скачать базу городов GeoNames и залить в таблицу cities
  check-content   проверить файлы трактовок и амулетов (ключи, обязательные поля)
  grant <email> <tier> [days]   выдать подписку вручную (для тестов и поддержки)
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

from . import amulets, geo, migrate, texts
from .astro.constants import ASPECTS, PLANETS, SIGN_KEYS
from .db import ex, q1, tx


def check_content() -> int:
    errors = 0
    items = texts.load_all()
    valid = {f"{p}.{s}" for p in PLANETS for s in SIGN_KEYS}
    valid |= {f"{p}.house{n}" for p in PLANETS for n in range(1, 13)}
    valid |= {f"asc.{s}" for s in SIGN_KEYS}
    order = PLANETS + ["asc"]
    valid |= {f"aspect.{a}.{asp[0]}.{b}" for i, a in enumerate(order) for b in order[i + 1:] for asp in ASPECTS}
    for key, item in items.items():
        if key not in valid:
            print(f"неизвестный ключ: {key}"); errors += 1
        for f in ("title", "meaning", "clean", "raw"):
            if not item.get(f):
                print(f"{key}: нет поля {f}"); errors += 1
    data = amulets.planet_data()
    for p in PLANETS:
        if p not in data:
            print(f"амулеты: нет планеты {p}"); errors += 1
            continue
        for f in ("stones", "metal", "color", "symbol", "rune", "day", "hand", "shop_query", "text"):
            if not data[p].get(f):
                print(f"амулеты {p}: нет поля {f}"); errors += 1
    print(f"трактовок: {len(items)} из {len(valid)} возможных; ошибок: {errors}")
    return errors


def grant(email: str, tier: int, days: int = 30) -> None:
    now = datetime.now(timezone.utc)
    with tx() as conn:
        user = q1(conn, "SELECT id FROM users WHERE email = ?", (email.lower(),))
        if not user:
            sys.exit(f"нет пользователя {email}")
        ex(conn, "INSERT INTO subscriptions (user_id, tier, starts_at, expires_at) VALUES (?,?,?,?)",
           (user["id"], tier, now.strftime("%Y-%m-%d %H:%M:%S"),
            (now + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")))
    print(f"{email}: уровень {tier} на {days} дней")


def main(argv: list[str]) -> None:
    migrate.run()
    cmd = argv[0] if argv else ""
    if cmd == "import-cities":
        print(f"городов загружено: {geo.import_cities()}")
    elif cmd == "check-content":
        sys.exit(1 if check_content() else 0)
    elif cmd == "grant" and len(argv) >= 3:
        grant(argv[1], int(argv[2]), int(argv[3]) if len(argv) > 3 else 30)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
