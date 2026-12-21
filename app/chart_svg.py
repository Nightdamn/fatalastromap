"""Круг натальной карты в SVG — как лист звёздного атласа.

Раскладка: асцендент слева (на 9 часах), знаки идут против часовой стрелки. Если домов
нет (время неизвестно или «небо сейчас»), 0° Овна стоит слева.
Глифы берутся из спрайта app/glyphs.py (<use href="#g-...">), цвета — классы в app.css
(блок «Круг карты»), поэтому этот файл отвечает только за геометрию.
"""
from __future__ import annotations

import math
from html import escape

from .astro.constants import SIGNS

SIZE = 640
C = SIZE / 2
R_PLATE = 318        # синяя плашка
R_SCALE = 304        # внешний край шкалы градусов
R_BAND_IN = 256      # внутренний край пояса знаков
R_STAR = 256         # точка истинного положения планеты («звезда»)
R_PLANET = 226       # глифы планет
R_DEG = 200          # подписи градусов
R_HOUSE = 176        # римские номера домов
R_INNER = 156        # круг аспектов
GLYPH = 22           # размер глифа планеты
SIGN_GLYPH = 24
MIN_GAP = 8.0        # минимальный зазор между глифами планет, градусы
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def _xy(lon: float, r: float, asc: float) -> tuple[float, float]:
    theta = math.radians(180 + (lon - asc))
    return C + r * math.cos(theta), C - r * math.sin(theta)


def _spread(lons: list[float]) -> list[float]:
    """Раздвинуть близкие планеты, чтобы глифы не налезали друг на друга."""
    if len(lons) < 2:
        return list(lons)
    order = sorted(range(len(lons)), key=lambda i: lons[i])
    pos = [lons[i] for i in order]
    for _ in range(60):
        moved = False
        for k in range(len(pos)):
            nxt = (k + 1) % len(pos)
            gap = (pos[nxt] - pos[k]) % 360
            if gap < MIN_GAP:
                push = (MIN_GAP - gap) / 2
                pos[k] -= push
                pos[nxt] += push
                moved = True
        if not moved:
            break
    out = [0.0] * len(lons)
    for k, i in enumerate(order):
        out[i] = pos[k] % 360
    return out


def _use(key: str, x: float, y: float, size: float, cls: str, title: str = "") -> str:
    t = f"<title>{escape(title)}</title>" if title else ""
    return (f'<g class="{cls}">{t}<use href="#g-{key}" x="{x - size / 2:.1f}" y="{y - size / 2:.1f}" '
            f'width="{size}" height="{size}"/></g>')


def render(chart: dict, label: str = "Натальная карта") -> str:
    asc = chart["angles"][0]["lon"] if chart["angles"] else 0.0
    p = [f'<svg class="wheel" viewBox="0 0 {SIZE} {SIZE}" xmlns="http://www.w3.org/2000/svg" '
         f'role="img" aria-label="{escape(label)}">']
    p.append(f'<circle class="w-plate" cx="{C}" cy="{C}" r="{R_PLATE}"/>')

    # Шкала градусов: деления через 1°, 5° и 10°, как рамка атласа.
    ticks = []
    for d in range(360):
        length = 13 if d % 10 == 0 else 8 if d % 5 == 0 else 4
        x1, y1 = _xy(d, R_SCALE, asc)
        x2, y2 = _xy(d, R_SCALE - length, asc)
        ticks.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    p.append(f'<path class="w-tick" d="{"".join(ticks)}"/>')
    p.append(f'<circle class="w-line" cx="{C}" cy="{C}" r="{R_SCALE}"/>')
    p.append(f'<circle class="w-line" cx="{C}" cy="{C}" r="{R_BAND_IN}"/>')

    # Пояс знаков: границы через 30° и глиф посередине.
    for i, (key, name, _in, _g, element) in enumerate(SIGNS):
        x1, y1 = _xy(i * 30, R_BAND_IN, asc)
        x2, y2 = _xy(i * 30, R_SCALE, asc)
        p.append(f'<line class="w-line" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        gx, gy = _xy(i * 30 + 15, (R_BAND_IN + R_SCALE - 12) / 2, asc)
        p.append(_use(key, gx, gy, SIGN_GLYPH, "w-sign", name))

    # Дома: куспиды пунктиром, оси — сплошные, номера римскими цифрами.
    houses = chart["houses"]
    if houses:
        p.append(f'<circle class="w-faint" cx="{C}" cy="{C}" r="{R_HOUSE + 14}"/>')
        for h in houses:
            axis = h["num"] in (1, 4, 7, 10)
            x1, y1 = _xy(h["lon"], R_INNER, asc)
            x2, y2 = _xy(h["lon"], R_SCALE if axis else R_BAND_IN, asc)
            p.append(f'<line class="{"w-axis" if axis else "w-cusp"}" x1="{x1:.1f}" y1="{y1:.1f}" '
                     f'x2="{x2:.1f}" y2="{y2:.1f}"/>')
            nxt = houses[h["num"] % 12]["lon"]
            mid = h["lon"] + ((nxt - h["lon"]) % 360) / 2
            nx, ny = _xy(mid, R_HOUSE, asc)
            p.append(f'<text class="w-house" x="{nx:.1f}" y="{ny:.1f}">{ROMAN[h["num"] - 1]}</text>')
        for a in chart["angles"]:
            x, y = _xy(a["lon"] + (3 if a["key"] == "asc" else -3), R_INNER + 12, asc)
            p.append(f'<text class="w-angle" x="{x:.1f}" y="{y:.1f}">{escape(a["glyph"])}</text>')

    p.append(f'<circle class="w-line" cx="{C}" cy="{C}" r="{R_INNER}"/>')
    p.append(f'<circle class="w-faint" cx="{C}" cy="{C}" r="{R_INNER * 0.55:.0f}"/>')
    p.append(f'<path class="w-faint" d="M{C - 8} {C}H{C + 8}M{C} {C - 8}V{C + 8}"/>')

    # Аспекты: хорды внутреннего круга. Соединения не рисуем — они видны по соседству глифов.
    by_key = {x["key"]: x for x in chart["points"]}
    by_key.update({a["key"]: a for a in chart["angles"]})
    for asp in chart["aspects"]:
        if asp["aspect"] == "conjunction":
            continue
        a, b = by_key[asp["a"]], by_key[asp["b"]]
        x1, y1 = _xy(a["lon"], R_INNER, asc)
        x2, y2 = _xy(b["lon"], R_INNER, asc)
        p.append(f'<line class="w-asp {asp["nature"]}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}">'
                 f'<title>{escape(asp["aspect_name"]).capitalize()}: {escape(asp["a_name"])} и {escape(asp["b_name"])}, '
                 f'орбис {asp["orb_text"]}</title></line>')

    # Планеты: «звезда» на истинной долготе, глиф и градус — на раздвинутой позиции.
    points = chart["points"]
    shown = _spread([x["lon"] for x in points])
    for pt, lon in zip(points, shown):
        sx, sy = _xy(pt["lon"], R_STAR, asc)
        big = pt["key"] in ("sun", "moon")
        p.append(f'<circle class="w-star{" lum" if big else ""}" cx="{sx:.1f}" cy="{sy:.1f}" r="{4 if big else 2.8}"/>')
        lx1, ly1 = _xy(pt["lon"], R_STAR - 6, asc)
        lx2, ly2 = _xy(lon, R_PLANET + GLYPH / 2 + 2, asc)
        p.append(f'<line class="w-lead" x1="{lx1:.1f}" y1="{ly1:.1f}" x2="{lx2:.1f}" y2="{ly2:.1f}"/>')
        gx, gy = _xy(lon, R_PLANET, asc)
        title = f'{pt["name"]} {pt["sign_in"]} {pt["deg_text"]}' + (", ретроградный" if pt["retro"] else "")
        p.append(_use(pt["key"], gx, gy, GLYPH, f'w-planet{" lum" if big else ""}', title))
        dx, dy = _xy(lon, R_DEG, asc)
        retro = '<tspan class="w-retro" dx="1">R</tspan>' if pt["retro"] else ""
        p.append(f'<text class="w-deg" x="{dx:.1f}" y="{dy:.1f}">{pt["deg"]}°{retro}</text>')

    p.append("</svg>")
    return "".join(p)


R_HIS = 182          # двойной круг: кольцо его планет (внутри её кольца)


def render_synastry(her: dict, his: dict, aspects: list[dict]) -> str:
    """Двойной круг совместимости: основа — её карта (знаки, дома, её планеты снаружи),
    его планеты на внутреннем кольце, хорды — аспекты между его и её точками."""
    asc = her["angles"][0]["lon"] if her["angles"] else 0.0
    base = render({**her, "aspects": []}, "Совместимость: двойной круг")
    p = []
    p.append(f'<circle class="w-faint" cx="{C}" cy="{C}" r="{R_HIS + 16}"/>')
    pts = [x for x in his["points"] if x["key"] not in ("south_node",)]
    shown = _spread([x["lon"] for x in pts])
    for pt, lon in zip(pts, shown):
        sx, sy = _xy(pt["lon"], R_INNER, asc)
        p.append(f'<circle class="w-star his" cx="{sx:.1f}" cy="{sy:.1f}" r="2.6"/>')
        gx, gy = _xy(lon, R_HIS, asc)
        p.append(_use(pt["key"], gx, gy, 18, "w-planet his", f'Его {pt["name"]} {pt["sign_in"]} {pt["deg_text"]}'))
    for a in aspects:
        if a["type"] == "conj":
            continue
        x1, y1 = _xy(a["his_lon"], R_INNER, asc)
        x2, y2 = _xy(a["her_lon"], R_INNER, asc)
        p.append(f'<line class="w-asp {a["nature"]}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}">'
                 f'<title>Его {escape(a["his_name"])} и её {escape(a["her_name"])}: {escape(a["aspect_name"])}</title></line>')
    # Римские номера домов прячем: на их месте кольцо его планет.
    return base.replace("</svg>", "".join(p) + "</svg>").replace('class="w-house"', 'class="w-house" visibility="hidden"')
