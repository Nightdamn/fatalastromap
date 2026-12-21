"""Аккаунты: регистрация, вход по email и паролю, сессии в cookie.

Пароли хранятся как scrypt-хеш (стандартная библиотека Python, без зависимостей).
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from fastapi import Request, Response

from .config import settings
from .db import ex, q1, tx

COOKIE = "fam_sid"
SESSION_DAYS = 30
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD = 8


class AuthError(Exception):
    """Ошибка, которую можно показать человеку как есть."""


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def check_password(password: str, stored: str) -> bool:
    try:
        _, salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)


def _sha(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


# Простая защита от перебора: не больше 10 попыток входа с одного IP за 10 минут.
_attempts: dict[str, deque] = defaultdict(deque)


def _rate_limited(ip: str, limit: int = 10, window: int = 600) -> bool:
    now = time.monotonic()
    dq = _attempts[ip]
    while dq and now - dq[0] > window:
        dq.popleft()
    if len(dq) >= limit:
        return True
    dq.append(now)
    return False


def register(email: str, password: str) -> int:
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        raise AuthError("Похоже, это не email")
    if len(password) < MIN_PASSWORD:
        raise AuthError(f"Пароль — минимум {MIN_PASSWORD} символов")
    with tx() as conn:
        if q1(conn, "SELECT 1 FROM users WHERE email = ?", (email,)):
            raise AuthError("Такой email уже зарегистрирован — попробуйте войти")
        return ex(conn, "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                  (email, hash_password(password)))


def authenticate(email: str, password: str, ip: str) -> int:
    if _rate_limited(ip):
        raise AuthError("Слишком много попыток. Подождите 10 минут")
    with tx() as conn:
        user = q1(conn, "SELECT id, password_hash FROM users WHERE email = ?",
                  (email.strip().lower(),))
    if not user or not check_password(password, user["password_hash"]):
        raise AuthError("Неверный email или пароль")
    return user["id"]


def start_session(response: Response, user_id: int) -> None:
    raw = secrets.token_urlsafe(32)
    with tx() as conn:
        ex(conn, "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
           (_sha(raw), user_id, _iso(_utcnow() + timedelta(days=SESSION_DAYS))))
    response.set_cookie(COOKIE, raw, max_age=SESSION_DAYS * 86400, httponly=True,
                        secure=settings.cookie_secure, samesite="lax", path="/")


def end_session(request: Request, response: Response) -> None:
    raw = request.cookies.get(COOKIE)
    if raw:
        with tx() as conn:
            ex(conn, "DELETE FROM sessions WHERE token_hash = ?", (_sha(raw),))
    response.delete_cookie(COOKIE, path="/")


def current_user(request: Request) -> dict | None:
    """Пользователь по cookie сессии или None. Кешируется на время запроса."""
    if hasattr(request.state, "user"):
        return request.state.user
    user = None
    raw = request.cookies.get(COOKIE)
    if raw:
        with tx() as conn:
            user = q1(conn, """
                SELECT u.id, u.email, u.is_admin FROM sessions s JOIN users u ON u.id = s.user_id
                 WHERE s.token_hash = ? AND s.expires_at > ?""", (_sha(raw), _iso(_utcnow())))
    request.state.user = user
    return user
