"""Трактовки: тексты из content/interpretations/*.yaml.

Каждая трактовка — смысл (тезисы по методике geocult) и два текста нашего голоса:
clean («прилично») и raw («без цензуры», 18+). Подробно — docs/VOICE.md.

Тексты планет показываются микропостами: сводка (content/meta.yaml) + знак + дом.

Ключи:
  <планета>.<знак>          sun.aries        — планета в знаке
  <планета>.house<N>        moon.house4      — планета в доме
  asc.<знак>                asc.leo          — асцендент в знаке
  aspect.<a>.<аспект>.<b>   aspect.sun.square.moon (a и b по порядку из constants.POINTS)
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .astro.constants import KARMIC, PLANETS, POINTS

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


# Разметка рода в текстах: {мужская форма|женская форма}, например «ты {готов|готова}».
GENDER_RE = re.compile(r"\{([^{}|]*)\|([^{}|]*)\}")


def apply_gender(text: str, gender: str | None) -> str:
    """Подставить форму по полу. Пол неизвестен (старые карты) — обе формы через косую черту."""
    if gender == "m":
        return GENDER_RE.sub(r"\1", text)
    if gender == "f":
        return GENDER_RE.sub(r"\2", text)
    return GENDER_RE.sub(lambda m: f"{m[1]}/{m[2]}" if m[1] != m[2] else m[1], text)


def _pick(item: dict, mode: str) -> str:
    return (item.get(mode) or item.get("clean") or "").strip()


# Гендерные трактовки (классическая астрология): у мужчины Венера — кого выбираешь, Луна — с кем
# надолго; у женщины то же показывают Марс и Солнце. Ключи partner.<m|f>.<планета>.<знак>.
PARTNER = {
    "m": {"venus": "Кого ты выбираешь", "moon": "С кем надолго"},
    "f": {"mars": "Кого ты выбираешь", "sun": "С кем надолго"},
}


@lru_cache(maxsize=1)
def meta() -> dict:
    """Справочник для сводки: суть планет, манера знаков, сферы домов (content/meta.yaml)."""
    return yaml.safe_load((CONTENT_DIR.parent / "meta.yaml").read_text(encoding="utf-8"))


def house_name(num: int) -> str:
    return meta()["houses"][num]["name"]


def summary(point: dict, house: int | None) -> str:
    """Строка-сводка микропоста по формуле «планета = что, знак = как, дом = где»."""
    m = meta()
    planet = m["planets"][point["key"]]
    line = f"{planet.get('name', point['name'])} — это {planet['core']}. У тебя {planet['pronoun']} действует {m['signs'][point['sign']]}"
    if house:
        line += f". Проявляется в темах: {m['houses'][house]['scene']}"
    return line + "."


# Творительный падеж для подписей аспектов: «Квадрат с Сатурном».
INSTRUMENTAL = {
    "sun": "Солнцем", "moon": "Луной", "mercury": "Меркурием", "venus": "Венерой", "mars": "Марсом",
    "jupiter": "Юпитером", "saturn": "Сатурном", "uranus": "Ураном", "neptune": "Нептуном",
    "pluto": "Плутоном", "asc": "Асцендентом",
}


def for_chart(chart: dict, mode: str = "clean", gender: str | None = None) -> dict:
    """Трактовки для карты по разделам и счётчик ещё не написанных.

    Раздел planets — микропосты: по одному на планету, в каждом сводка, трактовка
    знака, трактовка дома (если время рождения известно) и аспекты. Аспект показывается
    в посте той планеты, что стоит раньше в порядке POINTS (более личной), — без дублей.
    """
    texts = load_all()
    sections = {"angles": [], "planets": [], "karmic": [], "empty": []}
    posts: dict[str, dict] = {}
    missing = 0

    def text_of(key: str) -> str | None:
        nonlocal missing
        item = texts.get(key)
        if item and _pick(item, mode):
            return apply_gender(_pick(item, mode), gender)
        missing += 1
        return None

    for a in chart["angles"]:
        name = {"asc": "Асцендент", "mc": "Середина неба"}[a["key"]]
        body = text_of(f"{a['key']}.{a['sign']}")
        if body:
            sections["angles"].append({"title": f"{name} {a['sign_in']}", "parts": [{"text": body}]})

    for p in chart["points"]:
        if p["key"] not in PLANETS:
            continue
        house = p.get("house") if chart["time_known"] else None
        parts = []
        sign_text = text_of(f"{p['key']}.{p['sign']}")
        if sign_text:
            parts.append({"text": sign_text})
        if house:
            house_text = text_of(f"{p['key']}.house{house}")
            if house_text:
                parts.append({"label": f"{house} дом · {house_name(house)}", "text": house_text})
        if p["retro"]:
            retro_text = text_of(f"retro.{p['key']}")
            if retro_text:
                parts.append({"label": "Ретроградное движение", "text": retro_text})
        partner_label = PARTNER.get(gender or "", {}).get(p["key"])
        if partner_label:
            partner_text = text_of(f"partner.{gender}.{p['key']}.{p['sign']}")
            if partner_text:
                parts.append({"label": partner_label, "text": partner_text})
        title = f"{p['name']} {p['sign_in']}" + (f", {house} дом" if house else "") + (", ретроградный" if p["retro"] else "")
        post = {"key": p["key"], "sign": p["sign"], "title": title,
                "summary": summary(p, house), "parts": parts}
        posts[p["key"]] = post
        sections["planets"].append(post)

    for asp in chart["aspects"]:          # уже по порядку geocult: от Солнца дальше
        first, second = sorted((asp["a"], asp["b"]), key=lambda k: _ORDER.get(k, 999))
        if first not in posts or second not in INSTRUMENTAL:
            continue
        body = text_of(aspect_key(first, asp["aspect"], second))
        if body:
            orb = asp["orb_text"].replace(".", ",")
            posts[first]["parts"].append({
                "label": f"{asp['aspect_name'].capitalize()} с {INSTRUMENTAL[second]} · орбис {orb}",
                "text": body, "nature": asp["nature"]})
    # Хирон, Лилит, Селена, Северный и Южный узлы — каждый отдельным разделом, порядок как на geocult.
    # У узлов вместо обычных текстов знака и дома — подробные node_north / node_south и эзотерическая справка.
    by_key = {x["key"]: x for x in chart["points"]}
    for key in KARMIC:
        p = by_key[key]
        house = p.get("house") if chart["time_known"] else None
        parts = []
        if key in ("node", "south_node"):
            side = "north" if key == "node" else "south"
            prefix = f"node_{side}"
            lead = meta()["nodes_esoteric"][side]
        else:
            prefix, lead = key, None
        sign_text = text_of(f"{prefix}.{p['sign']}")
        if sign_text:
            parts.append({"text": sign_text, "lead": lead})
        if house:
            house_text = text_of(f"{prefix}.house{house}")
            if house_text:
                parts.append({"label": f"{house} дом · {house_name(house)}", "text": house_text})
        title = f"{p['name']} {p['sign_in']}" + (f", {house} дом" if house else "")
        sections["karmic"].append({"key": key, "section": p["name"], "title": title,
                                   "summary": summary(p, house), "parts": parts})

    # Общий вывод по оси узлов — отдельным разделом после Северного и Южного узла.
    north, south = by_key["node"], by_key["south_node"]
    house = north.get("house") if chart["time_known"] else None
    parts = []
    axis_sign = text_of(f"node.{north['sign']}")
    if axis_sign:
        parts.append({"text": axis_sign})
    if house:
        axis_house = text_of(f"node.house{house}")
        opposite = (house + 5) % 12 + 1
        if axis_house:
            parts.append({"label": f"{house} и {opposite} дом · {house_name(house)} и {house_name(opposite)}",
                          "text": axis_house})
    if parts:
        title = f"Северный узел {north['sign_in']}, Южный {south['sign_in']}" + (
            f", {house} и {(house + 5) % 12 + 1} дом" if house else "")
        sections["karmic"].append({"key": "node", "section": "Лунные узлы — общий вывод",
                                   "title": title, "summary": None, "parts": parts})

    # Пустые дома: без планет — трактовка по знаку на куспиде.
    if chart["time_known"]:
        occupied = {x["house"] for x in chart["points"] if x["key"] in PLANETS}
        for h in chart["houses"]:
            if h["num"] in occupied:
                continue
            body = text_of(f"cusp.house{h['num']}.{h['sign']}")
            if body:
                sections["empty"].append({"key": h["sign"], "title": f"{h['num']} дом {h['sign_in']} · {house_name(h['num'])}",
                                          "parts": [{"text": body}]})
    return {"sections": sections, "missing": missing}


def get(key: str, mode: str = "clean", gender: str | None = None) -> str | None:
    """Один текст по ключу (для совместимости и других страниц) или None, если не написан."""
    item = load_all().get(key)
    if not item or not _pick(item, mode):
        return None
    return apply_gender(_pick(item, mode), gender)
