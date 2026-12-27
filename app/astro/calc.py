"""Расчёт натальной карты. Чистые функции: на вход данные рождения, на выход словари.

Никакой базы и сети — всё можно проверить в тестах (tests/test_astro.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import swisseph as swe

from .constants import ANGLES, ASPECTS, FICTIVE, POINTS, SIGNS, dignity

# Путь к файлам эфемерид. Swiss Ephemeris хранит настройки отдельно для каждого потока,
# а FastAPI считает запросы в пуле потоков — поэтому путь задаётся в natal_chart каждый раз.
EPHE_PATH = str(Path(__file__).resolve().parents[2] / "data" / "ephe")

HOUSE_SYSTEM = b"P"           # Плацидус, как на geocult
HOUSE_FALLBACK = b"O"         # Порфирий: за полярным кругом Плацидус не строится
NOON = time(12, 0)


@dataclass(frozen=True)
class Birth:
    """Данные рождения так, как их ввёл человек: местные дата и время + координаты."""
    day: date
    clock: time | None        # None — время неизвестно
    lat: float
    lon: float
    tz: str                   # имя пояса IANA, например Europe/Moscow


def to_utc(birth: Birth) -> datetime:
    """Местное время рождения → UTC с учётом исторического пояса и летнего времени."""
    local = datetime.combine(birth.day, birth.clock or NOON).replace(tzinfo=ZoneInfo(birth.tz))
    return local.astimezone(timezone.utc)


def julian_day(utc: datetime) -> float:
    hours = utc.hour + utc.minute / 60 + utc.second / 3600
    return swe.julday(utc.year, utc.month, utc.day, hours, swe.GREG_CAL)


def sign_of(lon: float) -> dict:
    idx = int(lon // 30) % 12
    key, name, name_in, glyph, element = SIGNS[idx]
    deg_in_sign = lon - idx * 30
    d = int(deg_in_sign)
    m = int(round((deg_in_sign - d) * 60))
    if m == 60:
        d, m = d + 1, 0
    return {"sign": key, "sign_name": name, "sign_in": name_in, "sign_glyph": glyph,
            "element": element, "deg": d, "min": m, "deg_text": f"{d}°{m:02d}′"}


def house_of(lon: float, cusps: list[float]) -> int:
    """Номер дома (1–12), в который попадает долгота."""
    for i in range(12):
        start, end = cusps[i], cusps[(i + 1) % 12]
        span = (end - start) % 360
        if (lon - start) % 360 < span:
            return i + 1
    return 12


def angle_between(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return 360 - d if d > 180 else d


# Селена (Белая Луна) — условная точка российской школы: равномерно проходит круг примерно за 7 лет.
# Константы подобраны по картам geocult (разброс ±0.3′); скорость как у тела 56 Swiss Ephemeris.
# Подробно — docs/research/2026-12-21-selena-formula.md.
SELENA_JD0 = 2451545.0      # J2000.0
SELENA_L0 = 242.5317        # долгота Селены на J2000.0
SELENA_PERIOD = 2556.40966  # сутки


def selena_lon(jd: float) -> float:
    return (SELENA_L0 + 360.0 * (jd - SELENA_JD0) / SELENA_PERIOD) % 360


def find_aspects(points: list[dict]) -> list[dict]:
    """Мажорные аспекты между точками. Орбис пары — больший из двух орбисов точек."""
    result = []
    points = [p for p in points if p["key"] != "south_node"]   # его аспекты дублируют Северный узел
    for i, p in enumerate(points):
        for q in points[i + 1:]:
            if {p["key"], q["key"]} == {"asc", "mc"}:
                continue
            dist = angle_between(p["lon"], q["lon"])
            orb_limit = max(p["orb"], q["orb"])
            for key, name, angle, nature, glyph in ASPECTS:
                orb = abs(dist - angle)
                if orb <= orb_limit:
                    result.append({
                        "a": p["key"], "b": q["key"], "a_name": p["name"], "b_name": q["name"],
                        "aspect": key, "aspect_name": name, "nature": nature, "glyph": glyph,
                        "orb": round(orb, 2), "orb_text": f"{orb:.1f}°",
                    })
                    break
    # Порядок как на geocult: от Солнца дальше по списку точек (Солнце–Луна, Солнце–Меркурий, …),
    # углы карты в конце.
    order = {p["key"]: i for i, p in enumerate(points)}
    result.sort(key=lambda x: tuple(sorted((order[x["a"]], order[x["b"]]))))
    return result


def natal_chart(birth: Birth, at: tuple[float, float] | None = None) -> dict:
    """Полная натальная карта: точки, дома, углы, аспекты.

    at — (широта, долгота) для релокации: момент рождения тот же, а дома и углы
    считаются для другого места. Планеты и аспекты между ними от места не зависят.
    """
    house_lat, house_lon = at if at else (birth.lat, birth.lon)
    swe.set_ephe_path(EPHE_PATH)
    utc = to_utc(birth)
    jd = julian_day(utc)
    flags = swe.FLG_SWIEPH | swe.FLG_SPEED
    time_known = birth.clock is not None

    points = []
    for key, body, name, glyph, orb, personal in POINTS:
        if key == "south_node":
            north = points[-1]
            lon, speed = (north["lon"] + 180) % 360, north["speed"]
        elif key == "selena":
            lon, speed = selena_lon(jd), 360.0 / SELENA_PERIOD
        else:
            xx = swe.calc_ut(jd, body, flags)[0]   # pysweph: (позиция, флаг, сообщение)
            lon, speed = xx[0] % 360, xx[3]
        points.append({
            "key": key, "name": name, "glyph": glyph, "orb": orb, "personal": personal,
            "lon": lon, "speed": speed, "retro": speed < 0 and key not in FICTIVE,
            **sign_of(lon),
            "dignity": None if key in FICTIVE else dignity(key, sign_of(lon)["sign"]),
        })

    houses, angles, house_system = [], [], None
    if time_known:
        try:
            cusps, ascmc = swe.houses_ex(jd, house_lat, house_lon, HOUSE_SYSTEM)
            house_system = "placidus"
        except swe.Error:
            cusps, ascmc = swe.houses_ex(jd, house_lat, house_lon, HOUSE_FALLBACK)
            house_system = "porphyry"
        cusps = list(cusps)
        if len(cusps) == 13:                 # pysweph отдаёт куспиды с 1-го индекса, 0-й пустой
            cusps = cusps[1:]
        cusps = [c % 360 for c in cusps[:12]]
        houses = [{"num": i + 1, "lon": c, **sign_of(c)} for i, c in enumerate(cusps)]
        for p in points:
            p["house"] = house_of(p["lon"], cusps)
        for (key, name, glyph, orb), lon in zip(ANGLES, (ascmc[0], ascmc[1])):
            angles.append({"key": key, "name": name, "glyph": glyph, "orb": orb,
                           "lon": lon % 360, **sign_of(lon % 360)})

    return {
        "utc": utc.isoformat(),
        "jd": jd,
        "time_known": time_known,
        "house_system": house_system,
        "points": points,
        "houses": houses,
        "angles": angles,
        "aspects": find_aspects(points + angles),
    }


# Реальные тела для режима «Небо» (фиктивные точки на небе не видны).
SKY_BODIES = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]


def sky_view(jd: float, lat: float, lon: float) -> dict:
    """Данные для вида неба над горизонтом (static/js/sky.js): местное звёздное время, широта,
    наклон эклиптики и экваториальные координаты планет на дату (RA и Dec в градусах).

    Звёзды из каталога даны на J2000, их прецессию к этой дате считает браузер (поле jd).
    """
    swe.set_ephe_path(EPHE_PATH)
    lst = (swe.sidtime(jd) * 15 + lon) % 360          # видимое звёздное время в градусах
    eps = swe.calc_ut(jd, swe.ECL_NUT)[0][0]           # истинный наклон эклиптики
    bodies = []
    for key, body, name, *_ in POINTS:
        if key in SKY_BODIES:
            xx = swe.calc_ut(jd, body, swe.FLG_SWIEPH | swe.FLG_EQUATORIAL)[0]
            bodies.append({"key": key, "name": name, "ra": round(xx[0], 3), "dec": round(xx[1], 3)})
    return {"jd": round(jd, 5), "lst": round(lst, 3), "lat": round(lat, 4), "eps": round(eps, 4), "bodies": bodies}
