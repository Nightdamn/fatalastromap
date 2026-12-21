"""Подбор амулетов для гармонизации карты.

Алгоритм (подробно — docs/AMULETS.md):
1. Ищем проблемные места (критерии geocult): планеты в изгнании или падении,
   в «слабых» домах (WEAK_HOUSES), сожжённые Солнцем, и напряжённые аспекты
   (квадрат, оппозиция) между планетами.
2. У каждого напряжённого аспекта «страдает» более личная планета (стоит раньше
   в списке POINTS): ей и нужен амулет. Аспекты, где обе планеты высшие
   (Юпитер…Плутон), пропускаем — они про поколение, а не про человека.
3. Группируем по планете, считаем вес (светила, управитель асцендента и тесные
   орбисы важнее), берём топ.
4. Для каждой планеты достаём из content/amulets/planets.yaml камни, металл, цвет,
   символы и тексты, а потом урезаем по уровню подписки (view).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import yaml

from .astro.calc import angle_between
from .texts import apply_gender
from .astro.constants import (ASPECT_BY_KEY, COMBUST_ORB, DIGNITY_NAMES, POINT_BY_KEY, POINTS,
                              RULERS, WEAK_HOUSES)

DATA = Path(__file__).resolve().parents[1] / "content" / "amulets" / "planets.yaml"
PLANET_ORDER = [p[0] for p in POINTS[:10]]
OUTER = {"jupiter", "saturn", "uranus", "neptune", "pluto"}
MAX_RECOMMENDATIONS = 4

# Что открывается на каком уровне подписки.
TIER_FIELDS = {
    0: ("stones",),
    1: ("metal", "color"),
    2: ("symbol", "rune", "day", "hand"),
    3: ("shop",),
}


@lru_cache(maxsize=1)
def planet_data() -> dict:
    return yaml.safe_load(DATA.read_text(encoding="utf-8"))["planets"]


def _base_weight(planet: str) -> float:
    if planet in ("sun", "moon"):
        return 3.0
    return 2.0 if POINT_BY_KEY[planet][5] else 1.0


def find_issues(chart: dict) -> list[dict]:
    """Проблемные места карты, сгруппированные по планете, которой нужен амулет."""
    by_planet: dict[str, dict] = {}

    def add(planet: str, reason: str, weight: float) -> None:
        item = by_planet.setdefault(planet, {"planet": planet, "reasons": [], "weight": 0.0})
        item["reasons"].append(reason)
        item["weight"] += weight

    points = {p["key"]: p for p in chart["points"]}
    for p in chart["points"]:
        key = p["key"]
        if key not in PLANET_ORDER:
            continue
        if p["dignity"] in ("detriment", "fall"):
            add(key, f"{p['name']} {DIGNITY_NAMES[p['dignity']]} ({p['sign_name']})",
                _base_weight(key) + 1)
        if p.get("house") in WEAK_HOUSES.get(key, ()):
            add(key, f"{p['name']} в {p['house']} доме", _base_weight(key) * 0.6)
        if key not in ("sun", "moon") and angle_between(p["lon"], points["sun"]["lon"]) < COMBUST_ORB:
            add(key, f"{p['name']} в сожжении — ближе {COMBUST_ORB:.0f}° к Солнцу", _base_weight(key) * 0.6)

    for asp in chart["aspects"]:
        a, b = asp["a"], asp["b"]
        if ASPECT_BY_KEY[asp["aspect"]][3] != "hard":
            continue
        if a not in PLANET_ORDER or b not in PLANET_ORDER or {a, b} <= OUTER:
            continue
        target = a if PLANET_ORDER.index(a) < PLANET_ORDER.index(b) else b
        limit = max(POINT_BY_KEY[a][4], POINT_BY_KEY[b][4])
        tightness = max(0.0, (limit - asp["orb"]) / limit)
        add(target, f"{asp['a_name']} {asp['aspect_name']} {asp['b_name']} (орбис {asp['orb_text']})",
            _base_weight(target) * (0.5 + tightness))

    # Управитель асцендента — главная планета карты: её проблемы важнее.
    if chart["angles"]:
        ruler = RULERS[chart["angles"][0]["sign"]][0]
        if ruler in by_planet:
            by_planet[ruler]["weight"] += 1.5
            by_planet[ruler]["reasons"].insert(0, f"{POINT_BY_KEY[ruler][2]} — управитель асцендента, главная планета карты")

    issues = sorted(by_planet.values(), key=lambda x: -x["weight"])
    return issues[:MAX_RECOMMENDATIONS]


def _shop_links(query: str) -> list[dict]:
    return [
        {"name": "Ozon", "url": f"https://www.ozon.ru/search/?text={quote(query)}"},
        {"name": "Wildberries", "url": f"https://www.wildberries.ru/catalog/0/search.aspx?search={quote(query)}"},
    ]


def recommend(chart: dict, tier: int, mode: str = "clean", gender: str | None = None) -> list[dict]:
    """Рекомендации для карты с учётом уровня подписки.

    Закрытые поля не отдаются вовсе (их нет в ответе), а в locked указано,
    с какого уровня они откроются — шаблон покажет тизер.
    """
    data = planet_data()
    result = []
    for issue in find_issues(chart):
        info = data[issue["planet"]]
        text = info.get("text", {})
        rec = {
            "planet": issue["planet"],
            "planet_name": POINT_BY_KEY[issue["planet"]][2],
            "glyph": POINT_BY_KEY[issue["planet"]][3],
            "reasons": issue["reasons"],
            "text": apply_gender((text.get(mode) or text.get("clean") or "").strip(), gender),
            "locked": [],
        }
        full = {
            "stones": info["stones"],
            "metal": info["metal"],
            "color": info["color"],
            "symbol": info["symbol"],
            "rune": info["rune"],
            "day": info["day"],
            "hand": info["hand"],
            "shop": _shop_links(info["shop_query"]),
        }
        for level, fields in TIER_FIELDS.items():
            if level <= tier:
                rec.update({f: full[f] for f in fields})
            else:
                rec["locked"].append(level)
        result.append(rec)
    return result
