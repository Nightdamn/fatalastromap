"""Применить схему и пронумерованные миграции: python -m app.migrate"""
from __future__ import annotations

from pathlib import Path

from .db import ex, q, tx

HERE = Path(__file__).parent


def _migrations() -> list[tuple[int, Path]]:
    items = [(1, HERE / "schema.sql")]
    mdir = HERE / "migrations"
    if mdir.is_dir():
        for p in sorted(mdir.glob("*.sql")):
            items.append((int(p.name.split("_", 1)[0]), p))
    return items


def run() -> None:
    with tx() as conn:
        ex(conn, "CREATE TABLE IF NOT EXISTS schema_migrations ("
                 "version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT (datetime('now')))")
        done = {r["version"] for r in q(conn, "SELECT version FROM schema_migrations")}
    for version, path in _migrations():
        if version in done:
            continue
        with tx() as conn:
            conn.executescript(path.read_text(encoding="utf-8"))
            ex(conn, "INSERT INTO schema_migrations (version) VALUES (?)", (version,))
        print(f"applied migration {version}: {path.name}")


if __name__ == "__main__":
    run()
