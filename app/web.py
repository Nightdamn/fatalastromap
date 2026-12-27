"""Страницы и формы сайта."""
from __future__ import annotations

import re
import secrets
import time as _time
from datetime import date, datetime, time, timezone
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import accounts, amulets, billing, chart_svg, geo, geoip, texts, wheel_info
from .astro.calc import Birth, natal_chart, sky_view
from .glyphs import glyph, sprite
from .config import settings
from .db import ex, q, q1, tx

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
templates.env.globals.update(TIERS=billing.TIERS, glyph=glyph, sprite=sprite, house_name=texts.house_name)

MODE_COOKIE = "fam_mode"
GUEST_COOKIE = "fam_guest"        # карты, построенные до входа: привяжем к аккаунту при входе
DATE_RE = re.compile(r"^\s*(\d{1,2})[.\-/ ](\d{1,2})[.\-/ ](\d{4})\s*$")
TIME_RE = re.compile(r"^\s*(\d{1,2})[:.](\d{2})\s*$")


def _mode(request: Request) -> str:
    return "raw" if request.cookies.get(MODE_COOKIE) == "raw" else "clean"


def page(request: Request, name: str, status: int = 200, **ctx) -> HTMLResponse:
    user = accounts.current_user(request)
    ctx.update(user=user, mode=_mode(request),
               tier=billing.user_tier(user["id"]) if user else 0)
    return templates.TemplateResponse(request, name, ctx, status_code=status)


def _redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


def _safe_back(request: Request, fallback: str = "/") -> str:
    """Куда вернуться после действия: только путь на нашем же сайте."""
    ref = request.headers.get("referer") or ""
    path = urlparse(ref).path
    return path if path.startswith("/") and not path.startswith("//") else fallback


def _attach_guest_charts(request: Request, user_id: int) -> None:
    slugs = [s for s in (request.cookies.get(GUEST_COOKIE) or "").split(",") if s][:50]
    if slugs:
        with tx() as conn:
            conn.executemany("UPDATE charts SET user_id = ? WHERE slug = ? AND user_id IS NULL",
                             [(user_id, s) for s in slugs])


# ---------- главная и построение карты ----------

SKY_TTL = 600                 # «небо сейчас» для одной точки пересчитываем раз в 10 минут
SKY_DEFAULT = {"name": "Москва", "lat": 55.7558, "lon": 37.6173, "tz": "Europe/Moscow"}
_SKY: dict[tuple, tuple[float, dict]] = {}


def _sky_place(request: Request) -> dict:
    """Город посетителя по IP (локальная база, IP не сохраняется) или Москва по умолчанию."""
    point = geoip.lookup(request.client.host if request.client else None)
    if point:
        city = geo.nearest_city(*point)
        if city:
            return {"name": city["name"], "lat": city["lat"], "lon": city["lon"], "tz": city["tz"]}
    return SKY_DEFAULT


def sky_now(request: Request) -> dict:
    """Небо над городом посетителя прямо сейчас: планеты, дома и асцендент для этой точки."""
    place = _sky_place(request)
    key = (round(place["lat"], 1), round(place["lon"], 1))
    cached = _SKY.get(key)
    if cached and _time.time() - cached[0] < SKY_TTL:
        return cached[1]
    local = datetime.now(ZoneInfo(place["tz"])).replace(second=0, microsecond=0)
    chart = natal_chart(Birth(local.date(), local.time().replace(tzinfo=None),
                              place["lat"], place["lon"], place["tz"]))
    sun, moon = chart["points"][0], chart["points"][1]
    asc = chart["angles"][0] if chart["angles"] else None
    data = {
        "svg": chart_svg.render(chart, f"Небо сейчас, {place['name']}"),
        "info": wheel_info.build(chart, natal=False),
        "params": {**sky_view(chart["jd"], place["lat"], place["lon"]), "natal": False},
        "place": place["name"],
        "when": local.strftime("%d.%m.%Y, %H:%M") + " по местному времени",
        "summary": f"Солнце {sun['sign_in']}, Луна {moon['sign_in']}"
                   + (f", асцендент {asc['sign_in']}" if asc else ""),
    }
    if len(_SKY) > 500:
        _SKY.clear()
    _SKY[key] = (_time.time(), data)
    return data

@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return page(request, "index.html", form={}, error=None, sky=sky_now(request))


@router.get("/api/cities")
def api_cities(q: str = ""):
    return JSONResponse([{k: r[k] for k in ("id", "label", "lat", "lon", "tz")}
                         for r in geo.search_cities(q)])


@router.get("/api/health")
def health():
    return {"ok": True}


def _parse_birth(form: dict) -> tuple[Birth, str | None]:
    m = DATE_RE.match(form["birth_date"])
    if not m:
        raise ValueError("Дата рождения — в формате ДД.ММ.ГГГГ")
    try:
        day = date(int(m[3]), int(m[2]), int(m[1]))
    except ValueError:
        raise ValueError("Такой даты не бывает — проверьте день и месяц")
    if not (1800 <= day.year <= date.today().year):
        raise ValueError("Год рождения — от 1800 до текущего")
    clock = None
    if not form["time_unknown"]:
        t = TIME_RE.match(form["birth_time"])
        if not t or int(t[1]) > 23 or int(t[2]) > 59:
            raise ValueError("Время рождения — в формате ЧЧ:ММ, или отметьте «время неизвестно»")
        clock = time(int(t[1]), int(t[2]))
    try:
        lat, lon = float(form["lat"].replace(",", ".")), float(form["lon"].replace(",", "."))
    except ValueError:
        raise ValueError("Выберите город из подсказок или введите координаты")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Широта — от −90 до 90, долгота — от −180 до 180")
    if form["gender"] not in ("m", "f"):
        raise ValueError("Выберите пол: от него зависят обращение и часть трактовок")
    tz = form["tz"] or geo.tz_for(lat, lon)
    try:
        ZoneInfo(tz or "")
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Не удалось определить часовой пояс по координатам")
    return Birth(day, clock, lat, lon, tz), (clock.strftime("%H:%M") if clock else None)


def save_chart(conn, user_id: int | None, name: str, birth: Birth, time_str: str | None,
               place: str, gender: str | None) -> tuple[int, str]:
    """Сохранить карту или вернуть уже существующую с теми же данными (у того же пользователя).

    Так в кабинете не появляются дубли, когда одну и ту же карту строят повторно
    на главной или в совместимости. Возвращает (id, slug).
    """
    if user_id:
        same = q1(conn, """SELECT id, slug, name FROM charts WHERE user_id = ? AND birth_date = ?
                            AND COALESCE(birth_time, '') = ? AND ROUND(lat, 3) = ROUND(?, 3)
                            AND ROUND(lon, 3) = ROUND(?, 3) AND COALESCE(gender, '') = ?
                            ORDER BY id DESC LIMIT 1""",
                  (user_id, birth.day.isoformat(), time_str or "", birth.lat, birth.lon, gender or ""))
        if same:
            if name and not same["name"]:
                ex(conn, "UPDATE charts SET name = ? WHERE id = ?", (name, same["id"]))
            return same["id"], same["slug"]
    slug = secrets.token_urlsafe(8)
    chart_id = ex(conn, """INSERT INTO charts (slug, user_id, name, birth_date, birth_time, place, lat, lon, tz, gender)
                           VALUES (?,?,?,?,?,?,?,?,?,?)""",
                  (slug, user_id, name, birth.day.isoformat(), time_str, place, birth.lat, birth.lon, birth.tz, gender))
    return chart_id, slug


@router.post("/chart")
def create_chart(request: Request, name: str = Form(""), birth_date: str = Form(""),
                 birth_time: str = Form(""), time_unknown: str = Form(""), place: str = Form(""),
                 lat: str = Form(""), lon: str = Form(""), tz: str = Form(""), gender: str = Form("")):
    form = dict(name=name.strip()[:80], birth_date=birth_date, birth_time=birth_time,
                time_unknown=bool(time_unknown), place=place.strip()[:200], lat=lat, lon=lon, tz=tz,
                gender=gender)
    try:
        birth, time_str = _parse_birth(form)
    except ValueError as e:
        return page(request, "index.html", status=422, charts=[], form=form, error=str(e), sky=sky_now(request))
    user = accounts.current_user(request)
    with tx() as conn:
        _, slug = save_chart(conn, user["id"] if user else None, form["name"], birth, time_str,
                             form["place"], form["gender"])
    resp = _redirect(f"/c/{slug}")
    if not user:
        guest = [s for s in (request.cookies.get(GUEST_COOKIE) or "").split(",") if s][-19:]
        resp.set_cookie(GUEST_COOKIE, ",".join(guest + [slug]), max_age=30 * 86400,
                        httponly=True, samesite="lax", secure=settings.cookie_secure)
    return resp


def _load_chart(slug: str) -> dict | None:
    with tx() as conn:
        return q1(conn, "SELECT * FROM charts WHERE slug = ?", (slug,))


@router.get("/c/{slug}", response_class=HTMLResponse)
def show_chart(request: Request, slug: str):
    row = _load_chart(slug)
    if not row:
        return page(request, "not_found.html", status=404)
    clock = datetime.strptime(row["birth_time"], "%H:%M").time() if row["birth_time"] else None
    birth = Birth(date.fromisoformat(row["birth_date"]), clock, row["lat"], row["lon"], row["tz"])
    chart = natal_chart(birth)
    user = accounts.current_user(request)
    tier = billing.user_tier(user["id"]) if user else 0
    mode = _mode(request)
    return page(request, "chart.html", row=row, chart=chart, svg=chart_svg.render(chart),
                info=wheel_info.build(chart, mode, row.get("gender")),
                skyp={**sky_view(chart["jd"], row["lat"], row["lon"]), "natal": True, "noon": not chart["time_known"]},
                interp=texts.for_chart(chart, mode, row.get("gender")),
                amulets=amulets.recommend(chart, tier, mode, row.get("gender")),
                is_owner=bool(user and row["user_id"] == user["id"]))


@router.post("/c/{slug}/delete")
def delete_chart(request: Request, slug: str):
    user = accounts.current_user(request)
    if user:
        with tx() as conn:
            deleted = ex(conn, "DELETE FROM charts WHERE slug = ? AND user_id = ?", (slug, user["id"]))
        return _redirect("/account?deleted=1" if deleted else "/account")
    return _redirect("/login")


@router.post("/mode")
def set_mode(request: Request, mode: str = Form("clean"), adult: str = Form("")):
    resp = _redirect(_safe_back(request))
    if mode == "raw" and adult:
        resp.set_cookie(MODE_COOKIE, "raw", max_age=365 * 86400, samesite="lax",
                        secure=settings.cookie_secure)
    else:
        resp.delete_cookie(MODE_COOKIE)
    return resp


# ---------- аккаунт ----------

@router.get("/register", response_class=HTMLResponse)
def register_form(request: Request):
    return page(request, "auth.html", kind="register", error=None, email="")


@router.post("/register")
def register(request: Request, email: str = Form(""), password: str = Form("")):
    try:
        user_id = accounts.register(email, password)
    except accounts.AuthError as e:
        return page(request, "auth.html", status=422, kind="register", error=str(e), email=email)
    _attach_guest_charts(request, user_id)
    resp = _redirect("/account")
    accounts.start_session(resp, user_id)
    resp.delete_cookie(GUEST_COOKIE)
    return resp


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return page(request, "auth.html", kind="login", error=None, email="")


@router.post("/login")
def login(request: Request, email: str = Form(""), password: str = Form("")):
    ip = request.client.host if request.client else "?"
    try:
        user_id = accounts.authenticate(email, password, ip)
    except accounts.AuthError as e:
        return page(request, "auth.html", status=422, kind="login", error=str(e), email=email)
    _attach_guest_charts(request, user_id)
    resp = _redirect("/account")
    accounts.start_session(resp, user_id)
    resp.delete_cookie(GUEST_COOKIE)
    return resp


@router.post("/logout")
def logout(request: Request):
    resp = _redirect("/")
    accounts.end_session(request, resp)
    return resp


@router.get("/account", response_class=HTMLResponse)
def account(request: Request):
    user = accounts.current_user(request)
    if not user:
        return _redirect("/login")
    with tx() as conn:
        charts = q(conn, """SELECT slug, name, birth_date, birth_time, place FROM charts WHERE id IN (
                                SELECT MAX(id) FROM charts WHERE user_id = ?
                                 GROUP BY birth_date, COALESCE(birth_time, ''), ROUND(lat, 3), ROUND(lon, 3),
                                          COALESCE(gender, ''))
                             ORDER BY id DESC""", (user["id"],))
        pairs = q(conn, """SELECT p.slug, p.kind, m.name AS a_name, f.name AS b_name FROM pairs p
                            JOIN charts m ON m.id = p.chart_m_id JOIN charts f ON f.id = p.chart_f_id
                            WHERE p.user_id = ? ORDER BY p.id DESC""", (user["id"],))
    return page(request, "account.html", charts=charts, pairs=pairs,
                subscription=billing.active_subscription(user["id"]))


# ---------- подписка ----------

@router.get("/pricing", response_class=HTMLResponse)
def pricing(request: Request):
    return page(request, "pricing.html", demo=settings.payments_demo, error=None)


@router.post("/pay/{tier}")
def pay(request: Request, tier: int):
    user = accounts.current_user(request)
    if not user:
        return _redirect("/register")
    try:
        billing.pay(user["id"], tier)
    except billing.BillingError as e:
        return page(request, "pricing.html", status=422, demo=settings.payments_demo, error=str(e))
    return _redirect("/account?paid=1")


# ---------- релокация ----------

def relocation_diff(natal: dict, moved: dict) -> dict:
    """Что меняется при переезде: углы, дома планет, аспекты к асценденту и MC."""
    from .astro.constants import PLANETS
    angles = []
    for a, b in zip(natal["angles"], moved["angles"]):
        angles.append({"key": a["key"], "name": a["name"], "was": a, "now": b, "changed": a["sign"] != b["sign"]})
    houses = []
    for a, b in zip(natal["points"], moved["points"]):
        if a["key"] in PLANETS and a.get("house") != b.get("house"):
            houses.append({"key": a["key"], "name": a["name"], "was": a.get("house"), "now": b.get("house"),
                           "sign_in": a["sign_in"]})

    def angle_aspects(chart):
        return {(x["a"], x["aspect"], x["b"]): x for x in chart["aspects"] if {"asc", "mc"} & {x["a"], x["b"]}}
    old, new = angle_aspects(natal), angle_aspects(moved)
    return {"angles": angles, "houses": houses,
            "gained": [new[k] for k in new if k not in old], "lost": [old[k] for k in old if k not in new]}


@router.get("/c/{slug}/reloc", response_class=HTMLResponse)
def relocation(request: Request, slug: str, place: str = "", lat: str = "", lon: str = ""):
    row = _load_chart(slug)
    if not row:
        return page(request, "not_found.html", status=404)
    if not row["birth_time"]:
        return _redirect(f"/c/{slug}")
    try:
        la, lo = float(lat.replace(",", ".")), float(lon.replace(",", "."))
        assert -90 <= la <= 90 and -180 <= lo <= 180
    except (ValueError, AssertionError):
        return _redirect(f"/c/{slug}")
    clock = datetime.strptime(row["birth_time"], "%H:%M").time()
    birth = Birth(date.fromisoformat(row["birth_date"]), clock, row["lat"], row["lon"], row["tz"])
    natal, moved = natal_chart(birth), natal_chart(birth, at=(la, lo))
    diff = relocation_diff(natal, moved)
    mode = _mode(request)
    gender = row.get("gender")
    reading = []
    for a in diff["angles"]:
        if a["changed"]:
            name = "Асцендент" if a["key"] == "asc" else "Середина неба"
            text = texts.get(f"{a['key']}.{a['now']['sign']}", mode, gender)
            if text:
                reading.append({"title": f"{name} {a['now']['sign_in']}", "text": text})
    for h in diff["houses"]:
        text = texts.get(f"{h['key']}.house{h['now']}", mode, gender)
        if text:
            reading.append({"title": f"{h['name']} в {h['now']} доме · {texts.house_name(h['now'])}",
                            "key": h["key"], "text": text})
    # Аспекты, которые появляются после переезда: с описаниями, сначала гармоничные, потом напряжённые.
    # Соединение — по природе планеты: с «мягкими» гармоничное, с «жёсткими» напряжённое.
    # Пропавшие — так же по группам: уходит поддержка (гармоничные) и уходит напряжение (напряжённые).
    soft_planets = {"sun", "moon", "mercury", "venus", "jupiter", "node", "selena"}

    def grouped(items, prefix):
        out = {"soft": [], "hard": []}
        for x in items:
            point = x["b"] if x["a"] in ("asc", "mc") else x["a"]
            group = ("soft" if point in soft_planets else "hard") if x["nature"] == "neutral" else x["nature"]
            key = texts.aspect_key(x["a"], x["aspect"], x["b"])
            x["text"] = texts.get(prefix + key[len("aspect."):] if prefix else key, mode, gender)
            out[group].append(x)
        return out
    gained, lost = grouped(diff["gained"], ""), grouped(diff["lost"], "lost.")
    return page(request, "reloc.html", row=row, chart=moved, gained=gained, lost=lost, svg=chart_svg.render(moved, f"Релокация: {place}"),
                diff=diff, reading=reading, place=place.strip()[:200] or f"{la:.2f}, {lo:.2f}", lat=la, lon=lo)
