"""Круг натальной карты в SVG — как металлический прибор: стальной безель, воронёный циферблат,
латунные стрелки.

Раскладка: асцендент слева (на 9 часах), знаки идут против часовой стрелки. Если домов
нет (время неизвестно или «небо сейчас»), 0° Овна стоит слева.

Слои (снизу вверх):
  корпус и безель знаков (сталь) → циферблат (воронёная сталь) → дома и стрелки ASC/MC (латунь,
  неподвижная «рамка горизонта») → «небо»: знаки, планеты, аспекты (группа .w-sky, при загрузке
  проворачивается и встаёт на место — так движется небо относительно горизонта).

Каждый элемент, который можно нажать, несёт data-el — ключ карточки из app/wheel_info.py:
  p-<точка>, s-<знак>, h-<номер дома>, a-asc / a-mc, x-<a>-<аспект>-<b>.
Глифы берутся из спрайта app/glyphs.py (<use href="#g-...">), цвета и материалы — app.css
(блок «Круг карты») и градиенты в <defs> ниже. Этот файл отвечает за геометрию.
"""
from __future__ import annotations

import math
from html import escape

from .astro.constants import SIGNS
from .texts import aspect_key

SIZE = 640
C = SIZE / 2
R_RIM = 318          # внешний край корпуса (накатка)
R_SCALE = 304        # внешний край шкалы градусов
R_BAND_IN = 256      # внутренний край пояса знаков = край циферблата
R_STAR = 256         # точка истинного положения планеты
R_PLANET = 226       # глифы планет
R_DEG = 200          # подписи градусов
R_HOUSE = 176        # римские номера домов
R_INNER = 156        # круг аспектов
GLYPH = 22           # размер глифа планеты
SIGN_GLYPH = 24
MIN_GAP = 8.0        # минимальный зазор между глифами планет, градусы
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

# Материалы. Сталь — шлифованная полоса с бликами, латунь — тёплая с одним бликом.
DEFS = (
    '<defs>'
    '<linearGradient id="m-steel" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#6b7882"/><stop offset=".18" stop-color="#c9d2d8"/>'
    '<stop offset=".34" stop-color="#7d8a93"/><stop offset=".52" stop-color="#aab6be"/>'
    '<stop offset=".7" stop-color="#525d66"/><stop offset=".86" stop-color="#b3bec5"/>'
    '<stop offset="1" stop-color="#5d6a74"/></linearGradient>'
    '<linearGradient id="m-rim" x1="1" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#2b3238"/><stop offset=".3" stop-color="#8c9da7"/>'
    '<stop offset=".55" stop-color="#39424a"/><stop offset=".8" stop-color="#7a8892"/>'
    '<stop offset="1" stop-color="#252b30"/></linearGradient>'
    '<radialGradient id="m-dial" cx=".5" cy=".46" r=".6">'
    '<stop offset="0" stop-color="#1b2a31"/><stop offset=".7" stop-color="#111c21"/>'
    '<stop offset="1" stop-color="#0a1215"/></radialGradient>'
    '<linearGradient id="m-brass" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#8a5c24"/><stop offset=".35" stop-color="#e8c07a"/>'
    '<stop offset=".6" stop-color="#b07a2c"/><stop offset=".85" stop-color="#f0d08a"/>'
    '<stop offset="1" stop-color="#7a5222"/></linearGradient>'
    # Гравировка: светлый сдвиг под тёмной линией — как резец по стали.
    '<filter id="m-engrave" x="-10%" y="-10%" width="120%" height="130%">'
    '<feOffset in="SourceAlpha" dy=".8" result="o"/><feFlood flood-color="#eef3f6" flood-opacity=".55"/>'
    '<feComposite in2="o" operator="in" result="hi"/>'
    '<feMerge><feMergeNode in="hi"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '</defs>'
)


def _xy(lon: float, r: float, asc: float) -> tuple[float, float]:
    theta = math.radians(180 + (lon - asc))
    return C + r * math.cos(theta), C - r * math.sin(theta)


def _sector(lon1: float, lon2: float, r_in: float, r_out: float, asc: float) -> str:
    """Путь кольцевого сектора от lon1 до lon2 (против часовой) между радиусами."""
    span = (lon2 - lon1) % 360
    big = 1 if span > 180 else 0
    ax, ay = _xy(lon1, r_out, asc)
    bx, by = _xy(lon2, r_out, asc)
    cx, cy = _xy(lon2, r_in, asc)
    dx, dy = _xy(lon1, r_in, asc)
    # Долгота растёт против часовой, на экране это sweep-flag 0.
    return (f"M{ax:.1f} {ay:.1f}A{r_out} {r_out} 0 {big} 0 {bx:.1f} {by:.1f}"
            f"L{cx:.1f} {cy:.1f}A{r_in} {r_in} 0 {big} 1 {dx:.1f} {dy:.1f}Z")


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


def _use(key: str, x: float, y: float, size: float, cls: str, title: str = "", extra: str = "") -> str:
    t = f"<title>{escape(title)}</title>" if title else ""
    return (f'<g class="{cls}"{extra}>{t}<use href="#g-{key}" x="{x - size / 2:.1f}" y="{y - size / 2:.1f}" '
            f'width="{size}" height="{size}"/></g>')


def _hit(el: str, label: str) -> str:
    """Атрибуты нажимаемого элемента: ключ карточки и доступность с клавиатуры."""
    return f' data-el="{el}" tabindex="0" role="button" aria-label="{escape(label)}"'


def _needle(lon: float, asc: float, key: str, label: str) -> str:
    """Латунная стрелка оси (ASC или MC): от центра до шкалы, наконечник у своей точки,
    противовес — у противоположной (DSC или IC)."""
    tx, ty = _xy(lon, R_SCALE - 2, asc)
    bx, by = _xy(lon + 180, R_SCALE - 2, asc)
    # наконечник: ромб у точки оси
    lx, ly = _xy(lon + 2.2, R_SCALE - 22, asc)
    rx, ry = _xy(lon - 2.2, R_SCALE - 22, asc)
    nx, ny = _xy(lon, R_SCALE - 30, asc)
    abbr = "ASC" if key == "asc" else "MC"
    ax, ay = _xy(lon + (4 if key == "asc" else -4), R_INNER + 14, asc)
    return (f'<g class="w-needle"{_hit("a-" + key, label)}>'
            f'<line class="w-needle-hit" x1="{bx:.1f}" y1="{by:.1f}" x2="{tx:.1f}" y2="{ty:.1f}"/>'
            f'<line class="w-needle-bar" x1="{bx:.1f}" y1="{by:.1f}" x2="{tx:.1f}" y2="{ty:.1f}"/>'
            f'<path class="w-needle-tip" d="M{tx:.1f} {ty:.1f}L{lx:.1f} {ly:.1f}L{nx:.1f} {ny:.1f}L{rx:.1f} {ry:.1f}Z"/>'
            f'<text class="w-angle" x="{ax:.1f}" y="{ay:.1f}">{abbr}</text></g>')


def render(chart: dict, label: str = "Натальная карта") -> str:
    asc = chart["angles"][0]["lon"] if chart["angles"] else 0.0
    p = [f'<svg class="wheel" viewBox="0 0 {SIZE} {SIZE}" xmlns="http://www.w3.org/2000/svg" '
         f'role="group" aria-label="{escape(label)}">', DEFS]

    # Корпус: тёмное кольцо с накаткой, под ним стальная полоса шкалы и знаков, внутри циферблат.
    p.append(f'<circle class="w-rim" cx="{C}" cy="{C}" r="{R_RIM}"/>')
    knurl = []
    for d in range(0, 360, 2):
        x1, y1 = _xy(d, R_RIM - 1, 0)
        x2, y2 = _xy(d, R_SCALE + 3, 0)
        knurl.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    p.append(f'<path class="w-knurl" d="{"".join(knurl)}"/>')
    p.append(f'<circle class="w-band" cx="{C}" cy="{C}" r="{R_SCALE}"/>')
    p.append(f'<circle class="w-dial" cx="{C}" cy="{C}" r="{R_BAND_IN}"/>')

    # Неподвижная «рамка горизонта»: дома (сектора для нажатия, куспиды, номера).
    houses = chart["houses"]
    frame = []
    if houses:
        frame.append(f'<circle class="w-faint" cx="{C}" cy="{C}" r="{R_HOUSE + 14}"/>')
        for h in houses:
            nxt = houses[h["num"] % 12]["lon"]
            name = ROMAN[h["num"] - 1]
            frame.append(f'<path class="w-house-hit" d="{_sector(h["lon"], nxt, R_INNER, R_BAND_IN, asc)}"'
                         f'{_hit("h-" + str(h["num"]), f"{name} дом, {h["sign_name"]} {h["deg_text"]}")}/>')
        for h in houses:
            if h["num"] in (1, 4, 7, 10):
                continue
            x1, y1 = _xy(h["lon"], R_INNER, asc)
            x2, y2 = _xy(h["lon"], R_BAND_IN, asc)
            frame.append(f'<line class="w-cusp" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        for h in houses:
            nxt = houses[h["num"] % 12]["lon"]
            mid = h["lon"] + ((nxt - h["lon"]) % 360) / 2
            nx, ny = _xy(mid, R_HOUSE, asc)
            frame.append(f'<text class="w-house" x="{nx:.1f}" y="{ny:.1f}">{ROMAN[h["num"] - 1]}</text>')

    # «Небо»: всё, что вращается относительно горизонта.
    sky = ['<g class="w-sky">']
    ticks = []
    for d in range(360):
        length = 13 if d % 10 == 0 else 8 if d % 5 == 0 else 4
        x1, y1 = _xy(d, R_SCALE, asc)
        x2, y2 = _xy(d, R_SCALE - length, asc)
        ticks.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    sky.append(f'<path class="w-tick" filter="url(#m-engrave)" d="{"".join(ticks)}"/>')
    for i, (key, name, _in, _g, _el) in enumerate(SIGNS):
        sky.append(f'<path class="w-sign-hit" d="{_sector(i * 30, i * 30 + 30, R_BAND_IN, R_SCALE - 14, asc)}"'
                   f'{_hit("s-" + key, name)}/>')
    seps = []
    for i in range(12):
        x1, y1 = _xy(i * 30, R_BAND_IN, asc)
        x2, y2 = _xy(i * 30, R_SCALE, asc)
        seps.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    sky.append(f'<path class="w-engr" filter="url(#m-engrave)" d="{"".join(seps)}"/>')
    sky.append('<g class="w-signs" filter="url(#m-engrave)">')
    for i, (key, name, _in, _g, _el) in enumerate(SIGNS):
        gx, gy = _xy(i * 30 + 15, (R_BAND_IN + R_SCALE - 12) / 2, asc)
        sky.append(_use(key, gx, gy, SIGN_GLYPH, "w-sign", name))
    sky.append('</g>')
    sky.append(f'<circle class="w-line" cx="{C}" cy="{C}" r="{R_INNER}"/>')

    # Аспекты: хорды внутреннего круга. Соединения не рисуем — они видны по соседству глифов.
    by_key = {x["key"]: x for x in chart["points"]}
    by_key.update({a["key"]: a for a in chart["angles"]})
    for asp in chart["aspects"]:
        if asp["aspect"] == "conjunction":
            continue
        a, b = by_key[asp["a"]], by_key[asp["b"]]
        x1, y1 = _xy(a["lon"], R_INNER, asc)
        x2, y2 = _xy(b["lon"], R_INNER, asc)
        el = "x-" + aspect_key(asp["a"], asp["aspect"], asp["b"])[len("aspect."):].replace(".", "-")
        lab = f'{asp["aspect_name"].capitalize()}: {asp["a_name"]} и {asp["b_name"]}, орбис {asp["orb_text"]}'
        sky.append(f'<g class="w-asp-g"{_hit(el, lab)}>'
                   f'<line class="w-asp-hit" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'
                   f'<line class="w-asp {asp["nature"]}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/></g>')

    # Планеты: латунная «звезда» на истинной долготе, глиф и градус — на раздвинутой позиции.
    points = chart["points"]
    shown = _spread([x["lon"] for x in points])
    for pt, lon in zip(points, shown):
        sx, sy = _xy(pt["lon"], R_STAR, asc)
        big = pt["key"] in ("sun", "moon")
        sky.append(f'<circle class="w-star{" lum" if big else ""}" cx="{sx:.1f}" cy="{sy:.1f}" r="{4 if big else 2.8}"/>')
        lx1, ly1 = _xy(pt["lon"], R_STAR - 6, asc)
        lx2, ly2 = _xy(lon, R_PLANET + GLYPH / 2 + 2, asc)
        sky.append(f'<line class="w-lead" x1="{lx1:.1f}" y1="{ly1:.1f}" x2="{lx2:.1f}" y2="{ly2:.1f}"/>')
        gx, gy = _xy(lon, R_PLANET, asc)
        dx, dy = _xy(lon, R_DEG, asc)
        title = f'{pt["name"]} {pt["sign_in"]} {pt["deg_text"]}' + (", ретроградный" if pt["retro"] else "")
        retro = '<tspan class="w-retro" dx="1">R</tspan>' if pt["retro"] else ""
        sky.append(f'<g class="w-planet-g{" lum" if big else ""}"{_hit("p-" + pt["key"], title)}>'
                   f'<circle class="w-planet-hit" cx="{gx:.1f}" cy="{gy:.1f}" r="16"/>'
                   + _use(pt["key"], gx, gy, GLYPH, "w-planet")
                   + f'<text class="w-deg" x="{dx:.1f}" y="{dy:.1f}">{pt["deg"]}°{retro}</text></g>')
    sky.append("</g>")

    p += frame
    p += sky
    # Стрелки осей и ось прибора — поверх неба, они не вращаются.
    if houses:
        for a in chart["angles"]:
            p.append(_needle(a["lon"], asc, a["key"], f'{a["name"]} {a["sign_in"]} {a["deg_text"]}'))
    p.append(f'<circle class="w-pivot" cx="{C}" cy="{C}" r="9"/>'
             f'<path class="w-pivot-slot" d="M{C - 5.5} {C + 3}L{C + 5.5} {C - 3}"/>')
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
    # Римские номера домов прячем: на их месте кольцо его планет. Его кольцо кладём под стрелки осей.
    marker = '<g class="w-needle"'
    cut = base.find(marker)
    cut = cut if cut != -1 else base.rfind('<circle class="w-pivot"')
    out = base[:cut] + "".join(p) + base[cut:]
    return out.replace('class="w-house"', 'class="w-house" visibility="hidden"')
