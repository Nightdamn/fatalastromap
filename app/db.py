"""SQLite: соединение и тонкие хелперы.

Почему SQLite, а не PostgreSQL: ничего не нужно ставить, база — один файл,
для нашей нагрузки этого с запасом. Переезд на PostgreSQL — когда понадобится.
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

from .config import settings


def connect() -> sqlite3.Connection:
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


@contextmanager
def tx() -> Iterator[sqlite3.Connection]:
    """Соединение в транзакции: commit на выходе, rollback при исключении."""
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def q(conn: sqlite3.Connection, sql: str, params: Any = ()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def q1(conn: sqlite3.Connection, sql: str, params: Any = ()) -> dict | None:
    row = conn.execute(sql, params).fetchone()
    return dict(row) if row else None


def ex(conn: sqlite3.Connection, sql: str, params: Any = ()) -> int:
    """Выполнить запрос; вернуть id вставленной строки (для INSERT) или число изменённых."""
    cur = conn.execute(sql, params)
    return cur.lastrowid if sql.lstrip().upper().startswith("INSERT") else cur.rowcount
