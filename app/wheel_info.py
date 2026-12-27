"""Карточки круга: что показать, когда человек нажал на элемент круга карты.

Ключи совпадают с data-el в app/chart_svg.py:
  p-<точка>  планета или фиктивная точка      s-<знак>  знак зодиака
  h-<N>      дом                               a-asc / a-mc  оси
  x-<a>-<аспект>-<b>  линия аспекта (a и b в порядке texts.aspect_key)

Карточка = {"title", "meta", "text", "href", "cta"}. На странице карты href ведёт к трактовке
(якоря проставляет texts.for_chart: p-, k-, a-, e-, x-), на главной («небо сейчас») — к форме.
Страница кладёт словарь в <script type="application/json" id="wheel-info">, его читает
static/js/wheel.js.
"""
from __future__ import annotations

from .astro.constants import PLANETS, SIGNS
from . import texts

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

# Смысл аспекта как типа связи — для «неба сейчас» и для пар без трактовки.
ASPECT_SENSE = {
    "conjunction": "Соединение: темы двух точек сливаются и работают как одна.",
    "sextile": "Секстиль: возможность, которая открывается, если сделать шаг.",
    "square": "Квадрат: напряжение, которое не даёт сидеть на месте и толкает действовать.",
    "trine": "Трин: лёгкость, всё получается само, иногда слишком легко.",
    "opposition": "Оппозиция: качели между двумя полюсами, задача — найти баланс.",
}
ANGLE_SENSE = {
    "asc": "Асцендент — восходящий знак: внешность, манера держаться и первое впечатление.",
    "mc": "Середина неба — самая высокая точка карты: карьера, цели и то, каким тебя видит мир.",
}


def _first_sentences(text: str | None, n: int = 2) -> str:
    if not text:
        return ""
    para = text.split("\n\n")[0].strip()
    parts = [s for s in para.replace("! ", "!|").replace("? ", "?|").replace(". ", ".|").split("|") if s]
    return " ".join(parts[:n])


def _sign_name(key: str) -> str:
    return next(s[1] for s in SIGNS if s[0] == key)


def build(chart: dict, mode: str = "clean", gender: str | None = None, natal: bool = True) -> dict:
    """natal=True — страница карты (ссылки на трактовки), False — «небо сейчас» (ссылка на форму)."""
    m = texts.meta()
    info: dict[str, dict] = {}
    cta_sky = {"href": "#order", "cta": "Построить свою карту"}
    houses = chart["houses"]
    time_known = bool(houses)

    def link(anchor: str | None) -> dict:
        if not natal:
            return dict(cta_sky)
        return {"href": f"#{anchor}", "cta": "Читать полностью"} if anchor else {}

    # Точки
    for p in chart["points"]:
        house = p.get("house") if time_known else None
        core = m["planets"].get(p["key"], {}).get("core", "")
        where = f"{p['sign_name']} {p['deg_text']}" + (f" · {house} дом" if house else "") + (" · ретроградный" if p.get("retro") else "")
        text = f"{p['name']} — это {core}." if core else ""
        if natal:
            text += f" {m['signs'][p['sign']].capitalize()}."
            if house:
                text += f" Проявляется в темах: {m['houses'][house]['scene']}."
        else:
            text += f" Сейчас идёт {m['signs'][p['sign']]}."
        anchor = f"p-{p['key']}" if p["key"] in PLANETS else f"k-{p['key']}"
        info[f"p-{p['key']}"] = {"title": f"{p['name']} {p['sign_in']}", "meta": where, "text": text, **link(anchor)}

    # Знаки
    for key, name, sign_in, _g, _el in SIGNS:
        inside = [p for p in chart["points"] if p["sign"] == key]
        text = m["signs"][key].capitalize() + "."
        if inside:
            text += " " + ("Здесь: " if natal else "Сейчас здесь: ") + ", ".join(p["name"] for p in inside) + "."
        elif natal:
            text += " Планет в этом знаке нет."
        first = next((p for p in inside if p["key"] in PLANETS), inside[0] if inside else None)
        anchor = None
        if first:
            anchor = f"p-{first['key']}" if first["key"] in PLANETS else f"k-{first['key']}"
        info[f"s-{key}"] = {"title": name, "meta": "Знак зодиака", "text": text, **link(anchor)}

    # Дома
    occupied: dict[int, list] = {}
    for p in chart["points"]:
        if p["key"] in PLANETS and time_known:
            occupied.setdefault(p["house"], []).append(p)
    for h in houses:
        n = h["num"]
        inside = [p for p in chart["points"] if time_known and p.get("house") == n]
        text = f"Сферы: {m['houses'][n]['scene']}. Куспид {h['sign_in']}."
        if inside:
            text += " Здесь: " + ", ".join(p["name"] for p in inside) + "."
        else:
            text += " Планет нет: сфера идёт в стиле знака на куспиде."
        if n in occupied:
            anchor = f"p-{occupied[n][0]['key']}"
        elif n in (1, 10):
            anchor = "a-asc" if n == 1 else "a-mc"
        else:
            anchor = f"e-{n}"
        info[f"h-{n}"] = {"title": f"{ROMAN[n - 1]} дом · {m['houses'][n]['name']}",
                          "meta": f"{h['sign_name']} {h['deg_text']}", "text": text, **link(anchor)}

    # Оси
    for a in chart["angles"]:
        info[f"a-{a['key']}"] = {"title": f"{a['name']} {a['sign_in']}", "meta": a["deg_text"],
                                 "text": ANGLE_SENSE[a["key"]], **link(f"a-{a['key']}")}

    # Аспекты: в карте — начало трактовки, в «небе сейчас» — смысл типа аспекта.
    for asp in chart["aspects"]:
        if asp["aspect"] == "conjunction":
            continue
        key = texts.aspect_key(asp["a"], asp["aspect"], asp["b"])
        el = "x-" + key[len("aspect."):].replace(".", "-")
        body = texts.get(key, mode, gender) if natal else None
        text = _first_sentences(body) or ASPECT_SENSE[asp["aspect"]]
        nature = {"soft": "гармоничный", "hard": "напряжённый"}.get(asp["nature"], "")
        info[el] = {"title": f"{asp['a_name']}, {asp['aspect_name']}, {asp['b_name']}",
                    "meta": f"Орбис {asp['orb_text'].replace('.', ',')}" + (f" · {nature}" if nature else ""),
                    "text": text, **link(el if body else None)}
    return info
