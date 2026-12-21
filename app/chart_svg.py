"""Круг натальной карты в SVG. Рисуется на сервере, на вход — результат astro.natal_chart.

Раскладка: асцендент слева (на 9 часах), знаки идут против часовой стрелки.
Цвета и шрифты задаются классами в CSS (static/css/app.css, блок «chart»).
"""
from __future__ import annotations

import math
from html import escape

from .astro.constants import SIGNS

SIZE = 640
C = SIZE / 2
R_OUT = 310          # внешний край круга знаков
R_SIGN = 268         # внутренний край круга знаков
R_PLANET = 228       # где стоят глифы планет
R_HOUSE_NUM = 104    # номера домов
R_INNER = 90         # внутренний круг, в нём линии аспектов
MIN_GAP = 7.5        # минимальный зазор между глифами планет, градусы


def _xy(lon: float, r: float, asc: float) -> tuple[float, float]:
    theta = math.radians(180 + (lon - asc))
    return C + r * math.cos(theta), C - r * math.sin(theta)


def _spread(lons: list[float]) -> list[float]:
    """Раздвинуть близкие планеты, чтобы глифы не налезали друг на друга."""
    if not lons:
        return []
    order = sorted(range(len(lons)), key=lambda i: lons[i])
    pos = [lons[i] for i in order]
    for _ in range(50):
        moved = False
        for k in range(len(pos)):
            nxt = (k + 1) % len(pos)
            gap = (pos[nxt] - pos[k]) % 360
            if len(pos) > 1 and gap < MIN_GAP:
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


def render(chart: dict) -> str:
    asc = chart["angles"][0]["lon"] if chart["angles"] else 0.0
    parts = [f'<svg class="chart-wheel" viewBox="0 0 {SIZE} {SIZE}" xmlns="http://www.w3.org/2000/svg" '
             f'role="img" aria-label="Натальная карта">']
    parts.append(f'<circle class="ring-out" cx="{C}" cy="{C}" r="{R_OUT}"/>')
    parts.append(f'<circle class="ring-sign" cx="{C}" cy="{C}" r="{R_SIGN}"/>')
    parts.append(f'<circle class="ring-inner" cx="{C}" cy="{C}" r="{R_INNER}"/>')

    # Знаки: границы каждые 30° и глиф посередине.
    for i, (key, name, _in, glyph, element) in enumerate(SIGNS):
        x1, y1 = _xy(i * 30, R_SIGN, asc)
        x2, y2 = _xy(i * 30, R_OUT, asc)
        parts.append(f'<line class="sign-line" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        gx, gy = _xy(i * 30 + 15, (R_SIGN + R_OUT) / 2, asc)
        parts.append(f'<text class="sign-glyph el-{element}" x="{gx:.1f}" y="{gy:.1f}">'
                     f'<title>{escape(name)}</title>{glyph}</text>')

    # Дома: линии куспидов и номера.
    houses = chart["houses"]
    for h in houses:
        x1, y1 = _xy(h["lon"], R_INNER, asc)
        x2, y2 = _xy(h["lon"], R_SIGN, asc)
        cls = "cusp axis" if h["num"] in (1, 4, 7, 10) else "cusp"
        parts.append(f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        nxt = houses[h["num"] % 12]["lon"]
        mid = h["lon"] + ((nxt - h["lon"]) % 360) / 2
        nx, ny = _xy(mid, R_HOUSE_NUM, asc)
        parts.append(f'<text class="house-num" x="{nx:.1f}" y="{ny:.1f}">{h["num"]}</text>')
    for a in chart["angles"]:
        x, y = _xy(a["lon"], R_SIGN + 4, asc)
        parts.append(f'<text class="angle-label" x="{x:.1f}" y="{y:.1f}">{escape(a["glyph"])}</text>')

    # Аспекты: линии между точками на внутреннем круге.
    by_key = {p["key"]: p for p in chart["points"]}
    by_key.update({a["key"]: a for a in chart["angles"]})
    for asp in chart["aspects"]:
        if asp["aspect"] == "conjunction":
            continue
        p, q = by_key[asp["a"]], by_key[asp["b"]]
        x1, y1 = _xy(p["lon"], R_INNER, asc)
        x2, y2 = _xy(q["lon"], R_INNER, asc)
        parts.append(f'<line class="aspect {asp["nature"]}" x1="{x1:.1f}" y1="{y1:.1f}" '
                     f'x2="{x2:.1f}" y2="{y2:.1f}"><title>{escape(asp["a_name"])} — '
                     f'{escape(asp["aspect_name"])} — {escape(asp["b_name"])}</title></line>')

    # Планеты: метка на краю круга знаков, глиф на раздвинутой позиции.
    points = chart["points"]
    shown = _spread([p["lon"] for p in points])
    for p, lon in zip(points, shown):
        tx1, ty1 = _xy(p["lon"], R_SIGN, asc)
        tx2, ty2 = _xy(p["lon"], R_SIGN - 10, asc)
        parts.append(f'<line class="planet-tick" x1="{tx1:.1f}" y1="{ty1:.1f}" x2="{tx2:.1f}" y2="{ty2:.1f}"/>')
        gx, gy = _xy(lon, R_PLANET, asc)
        retro = '<tspan class="retro" dx="1" dy="-8">R</tspan>' if p["retro"] else ""
        parts.append(f'<text class="planet-glyph pl-{p["key"]}" x="{gx:.1f}" y="{gy:.1f}">'
                     f'<title>{escape(p["name"])} {escape(p["sign_in"])} {p["deg_text"]}</title>'
                     f'{p["glyph"]}\ufe0e{retro}</text>')
        dx, dy = _xy(lon, R_PLANET - 26, asc)
        parts.append(f'<text class="planet-deg" x="{dx:.1f}" y="{dy:.1f}">{p["deg"]}°</text>')

    parts.append("</svg>")
    return "".join(parts)
