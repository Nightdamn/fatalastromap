"""Города и часовые пояса.

- search_cities: подсказки для поля «Место рождения» (таблица cities из GeoNames);
- tz_for: пояс по координатам, когда человек ввёл их вручную;
- import_cities: заливка базы городов (python -m app.cli import-cities).
"""
from __future__ import annotations

import csv
import io
import re
import shutil
import tempfile
import urllib.request
import zipfile
from functools import lru_cache

from .db import ex, q, tx

GEONAMES_URL = "https://download.geonames.org/export/dump/cities1000.zip"
ADMIN1_URL = "https://download.geonames.org/export/dump/admin1CodesASCII.txt"
ALTNAMES_URL = "https://download.geonames.org/export/dump/alternateNamesV2.zip"   # ~200 МБ

COUNTRIES_RU = {
    "RU": "Россия", "UA": "Украина", "BY": "Беларусь", "KZ": "Казахстан", "UZ": "Узбекистан",
    "KG": "Киргизия", "TJ": "Таджикистан", "TM": "Туркмения", "AZ": "Азербайджан", "AM": "Армения",
    "GE": "Грузия", "MD": "Молдова", "LV": "Латвия", "LT": "Литва", "EE": "Эстония",
    "US": "США", "GB": "Великобритания", "DE": "Германия", "FR": "Франция", "IT": "Италия",
    "ES": "Испания", "PT": "Португалия", "PL": "Польша", "CZ": "Чехия", "SK": "Словакия",
    "HU": "Венгрия", "RO": "Румыния", "BG": "Болгария", "RS": "Сербия", "ME": "Черногория",
    "HR": "Хорватия", "GR": "Греция", "TR": "Турция", "CY": "Кипр", "IL": "Израиль",
    "AE": "ОАЭ", "TH": "Таиланд", "VN": "Вьетнам", "ID": "Индонезия", "IN": "Индия",
    "CN": "Китай", "JP": "Япония", "KR": "Южная Корея", "MN": "Монголия", "CA": "Канада",
    "MX": "Мексика", "BR": "Бразилия", "AR": "Аргентина", "AU": "Австралия", "NL": "Нидерланды",
    "BE": "Бельгия", "AT": "Австрия", "CH": "Швейцария", "SE": "Швеция", "NO": "Норвегия",
    "FI": "Финляндия", "DK": "Дания", "IE": "Ирландия", "EG": "Египет", "SG": "Сингапур",
    "MY": "Малайзия", "LK": "Шри-Ланка", "NP": "Непал", "CU": "Куба", "SI": "Словения",
    "BA": "Босния и Герцеговина", "MK": "Северная Македония", "AL": "Албания", "IS": "Исландия",
}

# Буквы, которых нет в русском алфавите: по ним отсеиваем украинские, белорусские,
# сербские, казахские и прочие кириллические написания.
_NOT_RU = re.compile(r"[іїєґўђјљњћџѓќәғқңөұүһ]", re.I)
_CYR = re.compile(r"^[А-Яа-яЁё][А-Яа-яЁё \-']*$")


def norm(s: str) -> str:
    """Ключ поиска: нижний регистр, ё→е, без лишних пробелов и дефисов по краям."""
    return re.sub(r"\s+", " ", s.lower().replace("ё", "е")).strip(" -")


def pick_russian(alternates: str) -> str | None:
    for name in alternates.split(","):
        name = name.strip()
        if _CYR.match(name) and not _NOT_RU.search(name):
            return name
    return None


def search_cities(query: str, limit: int = 10) -> list[dict]:
    key = norm(query)
    if len(key) < 2:
        return []
    hi = key + "\uffff"
    with tx() as conn:
        rows = q(conn, """
            SELECT id, name, name_en, region, country, lat, lon, tz, population FROM cities
             WHERE (key_ru >= ? AND key_ru < ?) OR (key_en >= ? AND key_en < ?)
             ORDER BY population DESC LIMIT ?""", (key, hi, key, hi, limit))
    for r in rows:
        r["country_name"] = COUNTRIES_RU.get(r["country"], r["country"])
        r["label"] = ", ".join(x for x in (r["name"], r["region"], r["country_name"]) if x)
    return rows


@lru_cache(maxsize=1)
def _tz_finder():
    from timezonefinder import TimezoneFinder
    return TimezoneFinder()


def tz_for(lat: float, lon: float) -> str | None:
    return _tz_finder().timezone_at(lng=lon, lat=lat)


def _download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "fatalastromap-import"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def _russian_names(ids: set[int]) -> dict[int, str]:
    """Русские названия из alternateNamesV2: предпочтительное (isPreferredName), иначе первое
    не разговорное и не историческое. Архив качается во временный файл и читается потоком."""
    best: dict[int, tuple[int, str]] = {}
    with tempfile.TemporaryFile() as tmp:
        req = urllib.request.Request(ALTNAMES_URL, headers={"User-Agent": "fatalastromap-import"})
        with urllib.request.urlopen(req, timeout=600) as r:
            shutil.copyfileobj(r, tmp, 1 << 20)
        tmp.seek(0)
        with zipfile.ZipFile(tmp) as z, z.open("alternateNamesV2.txt") as f:
            for raw in io.TextIOWrapper(f, encoding="utf-8"):
                parts = raw.rstrip("\n").split("\t")
                if len(parts) < 8 or parts[2] != "ru":
                    continue
                gid = int(parts[1])
                if gid not in ids or parts[6] == "1" or parts[7] == "1":   # разговорное / историческое
                    continue
                score = (2 if parts[4] == "1" else 0) + (1 if parts[5] == "1" else 0)
                if gid not in best or score > best[gid][0]:
                    best[gid] = (score, parts[3])
    return {gid: name for gid, (_, name) in best.items()}


def import_cities(with_russian: bool = True) -> int:
    """Скачать cities1000, admin1 и русские названия из GeoNames и перезалить таблицу cities."""
    admin1 = {}
    for line in _download(ADMIN1_URL).decode("utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            admin1[parts[0]] = parts[2]          # «RU.48» → «Moscow»
    archive = zipfile.ZipFile(io.BytesIO(_download(GEONAMES_URL)))
    text = archive.read("cities1000.txt").decode("utf-8")
    records = [f for f in csv.reader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE) if f[17]]
    russian = _russian_names({int(f[0]) for f in records}) if with_russian else {}
    rows = []
    for f in records:
        geoid, name_en, ascii_name, alternates = f[0], f[1], f[2], f[3]
        lat, lon, country, adm1, population, tz = f[4], f[5], f[8], f[10], f[14], f[17]
        name_ru = russian.get(int(geoid)) or pick_russian(alternates) or name_en
        rows.append((int(geoid), name_ru, name_en, admin1.get(f"{country}.{adm1}", ""), country,
                     float(lat), float(lon), tz, int(population or 0), norm(name_ru), norm(ascii_name)))
    with tx() as conn:
        ex(conn, "DELETE FROM cities")
        conn.executemany("INSERT INTO cities VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
    return len(rows)


def nearest_city(lat: float, lon: float, radius_km: float = 40.0) -> dict | None:
    """Самый крупный город в радиусе radius_km от точки (по IP точность ~десятки км),
    а если рядом никого — просто ближайший в квадрате ±1°."""
    import math
    dlat = 1.0
    dlon = 1.0 / max(math.cos(math.radians(lat)), 0.1)
    with tx() as conn:
        rows = q(conn, """SELECT name, region, country, lat, lon, tz, population FROM cities
                           WHERE lat BETWEEN ? AND ? AND lon BETWEEN ? AND ?""",
                 (lat - dlat, lat + dlat, lon - dlon, lon + dlon))
    if not rows:
        return None

    def dist(r: dict) -> float:
        x = math.radians(r["lon"] - lon) * math.cos(math.radians((r["lat"] + lat) / 2))
        y = math.radians(r["lat"] - lat)
        return 6371 * math.hypot(x, y)

    near = [r for r in rows if dist(r) <= radius_km]
    return max(near, key=lambda r: r["population"]) if near else min(rows, key=dist)
