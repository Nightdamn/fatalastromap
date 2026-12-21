"""Расчёт карты: сверка с известными положениями и крайние случаи."""
from datetime import date, time

import pytest

from app.astro.calc import Birth, angle_between, house_of, natal_chart, to_utc
from app.astro.constants import dignity

# 1 января 2000, 12:00 по Гринвичу — эпоха J2000, положения известны.
J2000 = Birth(date(2000, 1, 1), time(12, 0), 51.4779, 0.0, "Europe/London")


def point(chart, key):
    return next(p for p in chart["points"] if p["key"] == key)


def test_j2000_positions():
    c = natal_chart(J2000)
    assert point(c, "sun")["sign"] == "capricorn"
    assert point(c, "sun")["lon"] == pytest.approx(280.37, abs=0.02)
    assert point(c, "moon")["sign"] == "scorpio"
    assert point(c, "moon")["lon"] == pytest.approx(223.32, abs=0.05)
    assert point(c, "saturn")["retro"] is True
    asc = c["angles"][0]
    assert asc["sign"] == "aries" and asc["deg"] == 24
    assert c["house_system"] == "placidus"


def test_historic_timezone_moscow():
    # Летом 1985 в Москве было летнее время UTC+4, в 2012 — постоянное UTC+4, в 2020 — UTC+3.
    assert to_utc(Birth(date(1985, 7, 1), time(12, 0), 0, 0, "Europe/Moscow")).hour == 8
    assert to_utc(Birth(date(2012, 7, 1), time(12, 0), 0, 0, "Europe/Moscow")).hour == 8
    assert to_utc(Birth(date(2020, 7, 1), time(12, 0), 0, 0, "Europe/Moscow")).hour == 9


def test_unknown_time_has_no_houses():
    c = natal_chart(Birth(date(1990, 5, 5), None, 55.75, 37.62, "Europe/Moscow"))
    assert c["time_known"] is False
    assert c["houses"] == [] and c["angles"] == []
    assert "house" not in point(c, "sun")


def test_polar_fallback_to_porphyry():
    c = natal_chart(Birth(date(1990, 6, 1), time(3, 0), 69.35, 88.2, "Asia/Krasnoyarsk"))
    assert c["house_system"] == "porphyry"
    assert len(c["houses"]) == 12


def test_house_of_wraps_around_zero():
    cusps = [350, 20, 50, 80, 110, 140, 170, 200, 230, 260, 290, 320]
    assert house_of(355, cusps) == 1
    assert house_of(5, cusps) == 1
    assert house_of(25, cusps) == 2
    assert house_of(345, cusps) == 12


def test_angle_between():
    assert angle_between(10, 350) == 20
    assert angle_between(0, 180) == 180


def test_dignities():
    assert dignity("mars", "aries") == "rulership"
    assert dignity("sun", "aries") == "exaltation"
    assert dignity("venus", "aries") == "detriment"
    assert dignity("saturn", "aries") == "fall"
    assert dignity("pluto", "scorpio") == "rulership"
    assert dignity("jupiter", "leo") is None


def test_aspects_sorted_like_geocult_and_within_orb():
    c = natal_chart(J2000)
    order = {p["key"]: i for i, p in enumerate(c["points"] + c["angles"])}
    keys = [tuple(sorted((order[a["a"]], order[a["b"]]))) for a in c["aspects"]]
    assert keys == sorted(keys)          # от Солнца дальше по списку точек
    assert all(a["orb"] <= 8 for a in c["aspects"])
    # Солнце трин Сатурн — почти точный аспект на J2000.
    assert any({a["a"], a["b"]} == {"sun", "saturn"} and a["aspect"] == "trine" for a in c["aspects"])


def test_selena_matches_geocult():
    # Карты geocult: Селена Гомес 22.07.1992 12:19 (Техас) — Селена в Скорпионе 9°38′;
    # The Weeknd 16.02.1990 19:45 (Торонто) — Рак 4°46′.
    c = natal_chart(Birth(date(1992, 7, 22), time(12, 19), 32.78, -96.8, "America/Chicago"))
    assert point(c, "selena")["sign"] == "scorpio"
    assert point(c, "selena")["lon"] == pytest.approx(210 + 9 + 38 / 60, abs=0.05)
    c = natal_chart(Birth(date(1990, 2, 16), time(19, 45), 43.65, -79.38, "America/Toronto"))
    assert point(c, "selena")["lon"] == pytest.approx(90 + 4 + 46 / 60, abs=0.05)


def test_south_node_opposite_north():
    c = natal_chart(J2000)
    assert (point(c, "south_node")["lon"] - point(c, "node")["lon"]) % 360 == pytest.approx(180)


def test_relocation_changes_houses_not_planets():
    birth = Birth(date(1985, 8, 14), time(23, 10), 59.93, 30.33, "Europe/Moscow")
    home, danang = natal_chart(birth), natal_chart(birth, at=(16.07, 108.22))
    assert [p["lon"] for p in home["points"]] == [p["lon"] for p in danang["points"]]
    assert home["angles"][0]["lon"] != danang["angles"][0]["lon"]       # асцендент другой
