"""Настройки из окружения. Локально хватает значений по умолчанию; на сервере — файл .env."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _bool(name: str, default: bool = False) -> bool:
    v = os.environ.get(name)
    return default if v is None else v.strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    # SQLite-файл базы. Каталог data/ в git не попадает.
    db_path: Path = field(default_factory=lambda: Path(
        os.environ.get("DB_PATH", ROOT / "data" / "fatalastromap.db")))
    public_base_url: str = field(default_factory=lambda: os.environ.get(
        "PUBLIC_BASE_URL", "http://127.0.0.1:8000").rstrip("/"))
    # Локально по http cookie без флага Secure; на сервере COOKIE_SECURE=1.
    cookie_secure: bool = field(default_factory=lambda: _bool("COOKIE_SECURE", False))
    # Демо-оплата: кнопка «оплатить» сразу включает подписку. Настоящей кассы пока нет.
    payments_demo: bool = field(default_factory=lambda: _bool("PAYMENTS_DEMO", True))


settings = Settings()
