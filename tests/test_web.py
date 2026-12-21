"""Сквозная проверка сайта: построить карту, зарегистрироваться, оформить подписку."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, base_url="http://testserver")


def test_build_chart_as_guest_then_register_claims_it():
    r = client.post("/chart", data={"name": "Тест", "birth_date": "01.01.2000", "birth_time": "15:00",
                                     "place": "Москва", "lat": "55.7558", "lon": "37.6173", "tz": "",
                                     "gender": "f"},
                    follow_redirects=False)
    assert r.status_code == 303
    url = r.headers["location"]
    page = client.get(url)
    assert page.status_code == 200
    assert "Планеты" in page.text and "<svg" in page.text
    assert "Europe/Moscow" in page.text            # пояс определился по координатам

    r = client.post("/register", data={"email": "web@example.com", "password": "password123"},
                    follow_redirects=False)
    assert r.status_code == 303
    account = client.get("/account")
    assert url.split("/")[-1] in account.text       # гостевая карта привязалась к аккаунту


def test_bad_date_shows_error():
    r = client.post("/chart", data={"birth_date": "31.02.2000", "birth_time": "12:00",
                                     "lat": "55", "lon": "37", "gender": "m"})
    assert r.status_code == 422
    assert "Такой даты не бывает" in r.text


def test_foreign_origin_post_rejected():
    r = client.post("/logout", headers={"origin": "https://evil.example"})
    assert r.status_code == 403


def test_pay_requires_login():
    fresh = TestClient(app, base_url="http://testserver")
    r = fresh.post("/pay/1", follow_redirects=False)
    assert r.headers["location"] == "/register"


def test_raw_mode_requires_adult_confirmation():
    r = client.post("/mode", data={"mode": "raw"}, follow_redirects=False)
    assert "fam_mode=raw" not in r.headers.get("set-cookie", "")
    r = client.post("/mode", data={"mode": "raw", "adult": "1"}, follow_redirects=False)
    assert "fam_mode=raw" in r.headers.get("set-cookie", "")


def test_index_sky_falls_back_to_moscow():
    # У тестового клиента нет настоящего IP — небо строится над Москвой, с домами и асцендентом.
    r = client.get("/")
    assert r.status_code == 200
    assert "Небо сейчас · Москва" in r.text
    assert "асцендент" in r.text


def test_gender_required():
    r = client.post("/chart", data={"birth_date": "01.01.2000", "birth_time": "12:00",
                                     "lat": "55.75", "lon": "37.62", "tz": "Europe/Moscow"})
    assert r.status_code == 422 and "Выберите пол" in r.text


def test_gender_markup():
    from app.texts import apply_gender
    t = "Ты {готов|готова} и {сам|сама} знаешь"
    assert apply_gender(t, "m") == "Ты готов и сам знаешь"
    assert apply_gender(t, "f") == "Ты готова и сама знаешь"
    assert apply_gender(t, None) == "Ты готов/готова и сам/сама знаешь"


def test_delete_chart_only_by_owner():
    owner = TestClient(app, base_url="http://testserver")
    owner.post("/register", data={"email": "del-owner@example.com", "password": "password123"})
    r = owner.post("/chart", data={"birth_date": "02.02.1992", "birth_time": "10:00", "lat": "55.75",
                                    "lon": "37.62", "tz": "Europe/Moscow", "gender": "m"}, follow_redirects=False)
    slug = r.headers["location"].split("/")[-1]

    stranger = TestClient(app, base_url="http://testserver")
    stranger.post("/register", data={"email": "del-stranger@example.com", "password": "password123"})
    stranger.post(f"/c/{slug}/delete")
    assert owner.get(f"/c/{slug}").status_code == 200       # чужой удалить не смог

    r = owner.post(f"/c/{slug}/delete", follow_redirects=False)
    assert r.headers["location"] == "/account?deleted=1"
    assert owner.get(f"/c/{slug}").status_code == 404
    assert slug not in owner.get("/account").text


def test_relocation_page():
    r = client.post("/chart", data={"birth_date": "14.08.1985", "birth_time": "23:10", "lat": "59.93",
                                     "lon": "30.33", "tz": "Europe/Moscow", "gender": "m"}, follow_redirects=False)
    slug = r.headers["location"].split("/")[-1]
    page = client.get(f"/c/{slug}/reloc", params={"place": "Дананг", "lat": "16.068", "lon": "108.212"})
    assert page.status_code == 200 and "Что меняется" in page.text
    assert "Аспекты, которые пропадают" in page.text and "Ещё " not in page.text
    bad = client.get(f"/c/{slug}/reloc", params={"lat": "abc", "lon": "1"}, follow_redirects=False)
    assert bad.status_code == 303


def test_same_chart_not_duplicated_in_account():
    c = TestClient(app, base_url="http://testserver")
    c.post("/register", data={"email": "nodup@example.com", "password": "password123"})
    data = {"birth_date": "05.05.1995", "birth_time": "08:15", "lat": "55.75", "lon": "37.62",
            "tz": "Europe/Moscow", "gender": "f"}
    first = c.post("/chart", data=data, follow_redirects=False).headers["location"]
    second = c.post("/chart", data=data, follow_redirects=False).headers["location"]
    assert first == second                         # та же карта, а не новая
    assert c.get("/account").text.count('class="chart-row"') == 1


def test_compat_defaults_to_saved_charts():
    c = TestClient(app, base_url="http://testserver")
    c.post("/register", data={"email": "defaults@example.com", "password": "password123"})
    for g, d in (("m", "01.01.1980"), ("f", "02.02.1982")):
        c.post("/chart", data={"birth_date": d, "birth_time": "10:00", "lat": "55.75", "lon": "37.62",
                               "tz": "Europe/Moscow", "gender": g})
    page = c.get("/compat").text
    import re
    checked = re.findall(r'name="(m|f)_chart" value="([^"]*)" checked', page)
    assert {k for k, v in checked if v} == {"m", "f"}   # обе колонки — сохранённые карты
