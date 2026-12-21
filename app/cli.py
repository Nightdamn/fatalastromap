"""Служебные команды: python -m app.cli <команда>

  import-cities   скачать базу городов GeoNames и залить в таблицу cities
  import-geoip    скачать базу IP→город DB-IP Lite (раз в месяц) для «неба сейчас»
  check-content   проверить файлы трактовок и амулетов (ключи, обязательные поля)
  grant <email> <tier> [days]   выдать подписку вручную (для тестов и поддержки)
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

from . import amulets, geo, geoip, migrate, texts
from .astro.constants import ASPECTS, PLANETS, SIGN_KEYS
from .db import ex, q1, tx


# Аспекты, которых не бывает: Меркурий отходит от Солнца не дальше ~28°, Венера — не дальше ~48°,
# Меркурий от Венеры — не дальше ~76°; у Урана, Нептуна и Плутона часть аспектов не случалась
# у рождённых в 1900–2030 годах.
IMPOSSIBLE_ASPECTS = (
    {f"aspect.sun.{a}.mercury" for a in ("sextile", "square", "trine", "opposition")}
    | {f"aspect.sun.{a}.venus" for a in ("sextile", "square", "trine", "opposition")}
    | {f"aspect.mercury.{a}.venus" for a in ("square", "trine", "opposition")}
    | {f"aspect.uranus.{a}.neptune" for a in ("square", "trine")}
    | {f"aspect.neptune.{a}.pluto" for a in ("conjunction", "square", "trine", "opposition")}
)


def check_content() -> int:
    errors = 0
    items = texts.load_all()
    valid = {f"{p}.{s}" for p in PLANETS for s in SIGN_KEYS}
    valid |= {f"{p}.house{n}" for p in PLANETS for n in range(1, 13)}
    valid |= {f"asc.{s}" for s in SIGN_KEYS}
    order = PLANETS + ["asc"]
    valid |= {f"aspect.{a}.{asp[0]}.{b}" for i, a in enumerate(order) for b in order[i + 1:] for asp in ASPECTS}
    valid -= IMPOSSIBLE_ASPECTS
    for key in ("chiron", "lilith", "selena", "node"):
        valid |= {f"{key}.{s}" for s in SIGN_KEYS} | {f"{key}.house{n}" for n in range(1, 13)}
    valid |= {f"mc.{s}" for s in SIGN_KEYS}
    for side in ("node_north", "node_south"):
        valid |= {f"{side}.{s}" for s in SIGN_KEYS} | {f"{side}.house{n}" for n in range(1, 13)}
    valid |= {f"retro.{p}" for p in PLANETS[2:]}
    valid |= {f"cusp.house{n}.{s}" for n in range(1, 13) for s in SIGN_KEYS}
    valid |= {f"aspect.{p}.{a[0]}.mc" for p in PLANETS + ["node", "lilith", "selena", "chiron"] for a in ASPECTS}
    valid |= {f"aspect.{p}.{a[0]}.asc" for p in ("node", "lilith", "selena", "chiron") for a in ASPECTS}
    valid |= {f"aspect.{p}.{a[0]}.{f}" for p in PLANETS for f in ("node", "lilith", "selena", "chiron") for a in ASPECTS}
    # Релокация: что уходит, когда аспект к углу пропадает — для каждого аспекта к Asc и MC.
    valid |= {"lost." + k[len("aspect."):] for k in valid if k.startswith("aspect.") and k.endswith((".asc", ".mc"))}
    elements = ("fire", "earth", "air", "water")
    valid |= {f"blend.{k}.{a}.{b}" for k in ("sun_moon", "sun_asc") for a in elements for b in elements}
    from .synastry import OVERLAY_PLANETS, SPHERES, SYN_POINTS
    valid |= {f"syn.{a}.{t}.{b}" for a in SYN_POINTS for b in SYN_POINTS for t in ("conj", "soft", "hard")}
    valid |= {f"ovl.{g}.{p}.house{n}" for g in "mf" for p in OVERLAY_PLANETS for n in range(1, 13)}
    valid |= {f"sph.{s}.{lv}" for s in SPHERES for lv in ("high", "mid", "low")}
    from .synastry import BUSINESS_SPHERES
    valid |= {f"bus.{a}.{t}.{b}" for i, a in enumerate(SYN_POINTS) for b in SYN_POINTS[i:] for t in ("conj", "soft", "hard")}
    valid |= {f"bus_sph.{s}.{lv}" for s in BUSINESS_SPHERES for lv in ("high", "mid", "low")}
    for g, planets in texts.PARTNER.items():
        valid |= {f"partner.{g}.{p}.{s}" for p in planets for s in SIGN_KEYS}
    for key, item in items.items():
        if key not in valid:
            print(f"неизвестный ключ: {key}"); errors += 1
        for f in ("title", "meaning", "clean", "raw"):
            if not item.get(f):
                print(f"{key}: нет поля {f}"); errors += 1
        for f in ("clean", "raw"):
            leftover = texts.GENDER_RE.sub("", item.get(f) or "")
            if "{" in leftover or "}" in leftover:
                print(f"{key}.{f}: сломана разметка рода {{м|ж}}"); errors += 1
    m = texts.meta()
    for p in PLANETS:
        if p not in m["planets"]:
            print(f"meta: нет планеты {p}"); errors += 1
    for sgn in SIGN_KEYS:
        if sgn not in m["signs"]:
            print(f"meta: нет знака {sgn}"); errors += 1
    for n in range(1, 13):
        if n not in m["houses"]:
            print(f"meta: нет дома {n}"); errors += 1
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
    elif cmd == "import-geoip":
        print(f"база IP: {geoip.download()}")
    elif cmd == "check-content":
        sys.exit(1 if check_content() else 0)
    elif cmd == "grant" and len(argv) >= 3:
        grant(argv[1], int(argv[2]), int(argv[3]) if len(argv) > 3 else 30)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
