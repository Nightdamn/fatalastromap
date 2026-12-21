"""Город посетителя по IP — для «неба сейчас» на главной.

База DB-IP Lite City (лицензия CC BY 4.0, https://db-ip.com) лежит локально в data/geoip.mmdb:
IP посетителя никуда не отправляется и нигде не сохраняется.
Обновление раз в месяц: python -m app.cli import-geoip (сервер подхватит новый файл сам).
"""
from __future__ import annotations

import gzip
import ipaddress
import shutil
import urllib.request
from datetime import date
from pathlib import Path

from .config import settings

DB_FILE = settings.db_path.parent / "geoip.mmdb"
URL = "https://download.db-ip.com/free/dbip-city-lite-{month}.mmdb.gz"

_reader = None
_reader_mtime = 0.0


def _open():
    """Открыть базу; если файл обновили — переоткрыть. Нет файла — None."""
    global _reader, _reader_mtime
    try:
        mtime = DB_FILE.stat().st_mtime
    except FileNotFoundError:
        return None
    if _reader is None or mtime != _reader_mtime:
        import maxminddb
        _reader = maxminddb.open_database(str(DB_FILE))
        _reader_mtime = mtime
    return _reader


def lookup(ip: str | None) -> tuple[float, float] | None:
    """Координаты (широта, долгота) для IP или None: локальный адрес, нет базы, не нашли."""
    if not ip:
        return None
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return None
    if not addr.is_global:
        return None
    reader = _open()
    if reader is None:
        return None
    rec = reader.get(ip) or {}
    loc = rec.get("location") or {}
    if "latitude" not in loc or "longitude" not in loc:
        return None
    return float(loc["latitude"]), float(loc["longitude"])


def download() -> Path:
    """Скачать свежую базу (этот месяц, если ещё не вышла — прошлый) и атомарно заменить файл."""
    today = date.today()
    prev = date(today.year - (today.month == 1), (today.month - 2) % 12 + 1, 1)
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DB_FILE.with_suffix(".tmp")
    for month in (today.strftime("%Y-%m"), prev.strftime("%Y-%m")):
        req = urllib.request.Request(URL.format(month=month), headers={"User-Agent": "fatalastromap-import"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r, gzip.GzipFile(fileobj=r) as gz, open(tmp, "wb") as out:
                shutil.copyfileobj(gz, out, 1 << 20)
        except Exception:
            continue
        tmp.replace(DB_FILE)
        return DB_FILE
    raise RuntimeError("Не удалось скачать базу DB-IP")
