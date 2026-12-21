"""Трактовки: тексты из content/interpretations/*.yaml.

Каждая трактовка — смысл (тезисы по методике geocult) и два текста нашего голоса:
clean («прилично») и raw («без цензуры», 18+). Подробно — docs/VOICE.md.

Ключи:
  <планета>.<знак>          sun.aries        — планета в знаке
  <планета>.house<N>        moon.house4      — планета в доме
  asc.<знак>                asc.leo          — асцендент в знаке
  aspect.<a>.<аспект>.<b>   aspect.sun.square.moon (a и b по порядку из constants.POINTS)
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from .astro.constants import POINTS

CONTENT_DIR = Path(__file__).resolve().parents[1] / "content" / "interpretations"
MODES = ("clean", "raw")
_ORDER = {p[0]: i for i, p in enumerate(POINTS)}
_ORDER.update({"asc": 100, "mc": 101})


@lru_cache(maxsize=1)
def load_all() -> dict[str, dict]:
    """Все трактовки по ключу. Файлы читаются один раз; после правки — перезапуск сервера."""
    items: dict[str, dict] = {}
    for path in sorted(CONTENT_DIR.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for item in data.get("items", []):
            if item["key"] in items:
                raise ValueError(f"Трактовка {item['key']} повторяется ({path.name})")
            items[item["key"]] = item
    return items


def aspect_key(a: str, aspect: str, b: str) -> str:
    if _ORDER.get(a, 999) > _ORDER.get(b, 999):
        a, b = b, a
    return f"aspect.{a}.{aspect}.{b}"


def _pick(item: dict, mode: str) -> str:
    return (item.get(mode) or item.get("clean") or "").strip()


def for_chart(chart: dict, mode: str = "clean") -> dict:
    """Трактовки для карты, сгруппированные по разделам, и счётчик ещё не написанных."""
    texts = load_all()
    sections = {"angles": [], "signs": [], "houses": [], "aspects": []}
    missing = 0

    def add(section: str, key: str, title: str) -> None:
        nonlocal missing
        item = texts.get(key)
        if item and _pick(item, mode):
            sections[section].append({"key": key, "title": item.get("title") or title,
                                      "text": _pick(item, mode)})
        else:
            missing += 1

    for a in chart["angles"]:
        if a["key"] == "asc":
            add("angles", f"asc.{a['sign']}", f"Асцендент {a['sign_in']}")
    for p in chart["points"]:
        if p["key"] in ("node", "lilith", "chiron"):
            continue
        add("signs", f"{p['key']}.{p['sign']}", f"{p['name']} {p['sign_in']}")
    if chart["time_known"]:
        for p in chart["points"]:
            if p["key"] in ("node", "lilith", "chiron"):
                continue
            add("houses", f"{p['key']}.house{p['house']}", f"{p['name']} в {p['house']} доме")
    for asp in chart["aspects"]:
        if asp["a"] in ("node", "lilith", "chiron", "mc") or asp["b"] in ("node", "lilith", "chiron", "mc"):
            continue
        add("aspects", aspect_key(asp["a"], asp["aspect"], asp["b"]),
            f"{asp['a_name']} — {asp['aspect_name']} — {asp['b_name']}")
    return {"sections": sections, "missing": missing}
