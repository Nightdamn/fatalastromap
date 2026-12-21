"""Совместимость: расчёт, деловой режим и платный доступ."""
from datetime import date, time

from fastapi.testclient import TestClient

from app import billing, synastry
from app.astro.calc import Birth, natal_chart
from app.main import app

HIM = natal_chart(Birth(date(1985, 8, 14), time(23, 10), 59.93, 30.33, "Europe/Moscow"))
HER = natal_chart(Birth(date(1990, 3, 21), time(7, 30), 55.04, 82.93, "Asia/Novosibirsk"))


def test_cross_aspects_direction_matters():
    ab = {(a["his"], a["her"], a["aspect"]) for a in synastry.cross_aspects(HIM, HER)}
    ba = {(a["her"], a["his"], a["aspect"]) for a in synastry.cross_aspects(HER, HIM)}
    assert ab == ba            # те же контакты, роли поменялись местами


def test_scores_within_bounds():
    for kind in ("love", "business"):
        r = synastry.score(synastry.cross_aspects(HIM, HER), kind)
        assert 5 <= r["percent"] <= 95
        assert len(r["spheres"]) == 4 and all(5 <= s["value"] <= 95 for s in r["spheres"])


def test_business_score_symmetric():
    a = synastry.score(synastry.cross_aspects(HIM, HER), "business")
    b = synastry.score(synastry.cross_aspects(HER, HIM), "business")
    assert a["percent"] == b["percent"]


def test_overlays_need_host_houses():
    no_time = natal_chart(Birth(date(1990, 3, 21), None, 55.04, 82.93, "Asia/Novosibirsk"))
    assert synastry.overlays(HIM, no_time) == []
    assert len(synastry.overlays(HIM, HER)) == 7


def _new(prefix: str, d: str, gender: str | None = None) -> dict:
    data = {f"{prefix}_birth_date": d, f"{prefix}_birth_time": "12:00", f"{prefix}_place": "Москва",
            f"{prefix}_lat": "55.75", f"{prefix}_lon": "37.62", f"{prefix}_tz": "Europe/Moscow"}
    if gender:
        data[f"{prefix}_gender"] = gender
    return data


def test_love_pair_paywall():
    c = TestClient(app, base_url="http://testserver")
    c.post("/register", data={"email": "pair@example.com", "password": "password123"})
    r = c.post("/compat", data={"kind": "love", **_new("m", "14.08.1985"), **_new("f", "21.03.1990")},
               follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].startswith("/p/")
    url = r.headers["location"]
    total = len(synastry.cross_aspects(natal_chart(Birth(date(1985, 8, 14), time(12, 0), 55.75, 37.62, "Europe/Moscow")),
                                       natal_chart(Birth(date(1990, 3, 21), time(12, 0), 55.75, 37.62, "Europe/Moscow"))))
    free = c.get(url).text
    assert "По сферам" in free
    assert free.count('entry-sum">Орбис') == min(5, total)      # бесплатно — только пять главных
    from app.db import q1, tx
    with tx() as conn:
        uid = q1(conn, "SELECT id FROM users WHERE email = 'pair@example.com'")["id"]
    billing.pay(uid, 1)
    full = c.get(url).text
    assert full.count('entry-sum">Орбис') == total               # с подпиской — все


def test_business_pair_two_men():
    c = TestClient(app, base_url="http://testserver")
    r = c.post("/compat", data={"kind": "business", **_new("m", "14.08.1985", "m"), **_new("f", "02.02.1979", "m")},
               follow_redirects=False)
    assert r.status_code == 303
    page = c.get(r.headers["location"]).text
    assert "Деловая совместимость" in page and "Доверие и надёжность" in page


def test_business_requires_gender():
    c = TestClient(app, base_url="http://testserver")
    r = c.post("/compat", data={"kind": "business", **_new("m", "14.08.1985"), **_new("f", "02.02.1979", "f")})
    assert r.status_code == 422 and "Выберите пол" in r.text
