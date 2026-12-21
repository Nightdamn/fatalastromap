"""Совместимость: форма пары, страница пары /p/<slug>, удаление."""
from __future__ import annotations

import secrets
from datetime import date, datetime

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from . import accounts, billing, chart_svg, synastry, texts
from .astro.calc import Birth, natal_chart
from .db import ex, q, q1, tx
from .web import _mode, _parse_birth, _redirect, page

router = APIRouter()
FIELDS = ("name", "birth_date", "birth_time", "time_unknown", "place", "lat", "lon", "tz", "chart", "gender")
# Поля формы: префикс m_ — он (в деле — первый партнёр), f_ — она (в деле — второй партнёр).
SUBSCRIPTION_TIER = 1     # с какого уровня открываются все аспекты и дома


def _saved_charts(user: dict | None) -> dict[str, list[dict]]:
    if not user:
        return {"m": [], "f": [], "all": []}
    with tx() as conn:
        rows = q(conn, "SELECT slug, name, birth_date, place, gender FROM charts WHERE user_id = ? "
                       "AND gender IN ('m','f') ORDER BY id DESC", (user["id"],))
    return {"m": [r for r in rows if r["gender"] == "m"], "f": [r for r in rows if r["gender"] == "f"], "all": rows}


@router.get("/compat", response_class=HTMLResponse)
def compat_form(request: Request):
    user = accounts.current_user(request)
    kind = "business" if request.query_params.get("kind") == "business" else "love"
    return page(request, "compat.html", saved=_saved_charts(user), form={"m": {}, "f": {}}, kind=kind, error=None)


def _chart_birth(row: dict) -> Birth:
    clock = datetime.strptime(row["birth_time"], "%H:%M").time() if row["birth_time"] else None
    return Birth(date.fromisoformat(row["birth_date"]), clock, row["lat"], row["lon"], row["tz"])


@router.post("/compat")
async def compat_create(request: Request):
    data = await request.form()
    user = accounts.current_user(request)
    form = {p: {f: (data.get(f"{p}_{f}") or "").strip() for f in FIELDS} for p in "mf"}
    kind = "business" if data.get("kind") == "business" else "love"
    who = {"m": "Первый партнёр", "f": "Второй партнёр"} if kind == "business" else {"m": "Он", "f": "Она"}
    chart_ids = {}
    try:
        with tx() as conn:
            for p in "mf":
                fp = form[p]
                gender = fp["gender"] if kind == "business" else p
                if fp["chart"] and user:
                    sql = "SELECT id FROM charts WHERE slug = ? AND user_id = ?"
                    args = (fp["chart"], user["id"])
                    if kind == "love":
                        sql, args = sql + " AND gender = ?", args + (p,)
                    row = q1(conn, sql, args)
                    if not row:
                        raise ValueError(f"{who[p]}: выбранная карта не найдена")
                    chart_ids[p] = row["id"]
                    continue
                try:
                    birth, time_str = _parse_birth({**fp, "time_unknown": bool(fp["time_unknown"]), "gender": gender})
                except ValueError as e:
                    raise ValueError(f"{who[p]}: {e}")
                chart_ids[p] = ex(conn, """INSERT INTO charts (slug, user_id, name, birth_date, birth_time, place,
                                           lat, lon, tz, gender) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                                  (secrets.token_urlsafe(8), user["id"] if user else None, fp["name"][:80],
                                   birth.day.isoformat(), time_str, fp["place"][:200], birth.lat, birth.lon,
                                   birth.tz, gender))
            slug = secrets.token_urlsafe(8)
            ex(conn, "INSERT INTO pairs (slug, user_id, chart_m_id, chart_f_id, kind) VALUES (?,?,?,?,?)",
               (slug, user["id"] if user else None, chart_ids["m"], chart_ids["f"], kind))
    except ValueError as e:
        return page(request, "compat.html", status=422, saved=_saved_charts(user), form=form, kind=kind,
                    error=str(e))
    return _redirect(f"/p/{slug}")


@router.get("/p/{slug}", response_class=HTMLResponse)
def pair_page(request: Request, slug: str):
    with tx() as conn:
        pair = q1(conn, "SELECT * FROM pairs WHERE slug = ?", (slug,))
        if pair:
            m_row = q1(conn, "SELECT * FROM charts WHERE id = ?", (pair["chart_m_id"],))
            f_row = q1(conn, "SELECT * FROM charts WHERE id = ?", (pair["chart_f_id"],))
    if not pair or not m_row or not f_row:
        return page(request, "not_found.html", status=404)
    him, her = natal_chart(_chart_birth(m_row)), natal_chart(_chart_birth(f_row))
    kind = pair.get("kind") or "love"
    business = kind == "business"
    aspects = synastry.cross_aspects(him, her)
    result = synastry.score(aspects, kind)
    user = accounts.current_user(request)
    tier = billing.user_tier(user["id"]) if user else 0
    mode = _mode(request)
    full = tier >= SUBSCRIPTION_TIER

    sph_prefix = "bus_sph" if business else "sph"
    for s in result["spheres"]:
        s["text"] = texts.get(f"{sph_prefix}.{s['key']}.{s['level']}", mode)
    if business:
        # В деле направление не важно: «Солнце первого — Луна второго» и «Луна первого — Солнце второго»
        # дают один текст. Оставляем один аспект на пару и вид (самый точный), подпись — с обоими.
        merged: dict[tuple, dict] = {}
        for a in aspects:
            k = (synastry.pair_key(a["his"], a["her"]), a["type"])
            if k in merged:
                merged[k]["both"] = True
                if a["orb"] < merged[k]["orb"]:
                    merged[k].update({x: a[x] for x in ("orb", "orb_text", "tightness", "aspect", "aspect_name", "nature")})
            else:
                merged[k] = dict(a)
        aspects = list(merged.values())
    top = synastry.top_aspects(aspects, kind=kind)
    name_a = m_row["name"] or ("Первый партнёр" if business else "Он")
    name_b = f_row["name"] or ("Второй партнёр" if business else "Она")
    top_ids = {id(a) for a in top}
    shown, locked = [], []
    for a in aspects:
        if business:
            x, y = synastry.pair_key(a["his"], a["her"])
            if a.get("both"):
                a["title"] = f"{a['his_name']} и {a['her_name']} (в обе стороны): {a['aspect_name']}"
            else:
                a["title"] = f"{a['his_name']} ({name_a}) и {a['her_name']} ({name_b}): {a['aspect_name']}"
            key = f"bus.{x}.{a['type']}.{y}"
        else:
            a["title"] = f"Его {a['his_name']} и её {a['her_name']}: {a['aspect_name']}"
            key = f"syn.{a['his']}.{a['type']}.{a['her']}"
        if full or id(a) in top_ids:
            a["text"] = texts.get(key, mode)
            shown.append(a)
        else:
            locked.append(a)

    def overlay_view(owner, host, g):
        rows = synastry.overlays(owner, host)
        for r in rows:
            r["text"] = texts.get(f"ovl.{g}.{r['planet']}.house{r['house']}", mode) if full else None
            r["house_name"] = texts.house_name(r["house"])
        return rows

    return page(request, "pair.html", pair=pair, kind=kind, m=m_row, f=f_row, name_a=name_a, name_b=name_b,
                result=result, svg=chart_svg.render_synastry(her, him, aspects), shown=shown, locked=locked,
                full=full,
                his_in_her=[] if business else overlay_view(him, her, "m"),
                her_in_his=[] if business else overlay_view(her, him, "f"),
                need_tier=billing.TIERS[SUBSCRIPTION_TIER],
                is_owner=bool(user and pair["user_id"] == user["id"]))


@router.post("/p/{slug}/delete")
def pair_delete(request: Request, slug: str):
    user = accounts.current_user(request)
    if not user:
        return _redirect("/login")
    with tx() as conn:
        deleted = ex(conn, "DELETE FROM pairs WHERE slug = ? AND user_id = ?", (slug, user["id"]))
    return _redirect("/account?deleted=1" if deleted else "/account")
