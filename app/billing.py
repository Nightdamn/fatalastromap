"""Уровни подписки и оплата.

Сейчас оплата демо: «оплатить» сразу создаёт платёж со статусом paid и подписку на 30 дней.
Настоящая касса заменит только функцию pay(): остальной код смотрит на user_tier().
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .config import settings
from .db import ex, q1, tx

PERIOD_DAYS = 30

# Уровень 0 — бесплатно. Названия и цены — рабочие, их ещё будем обсуждать.
TIERS = [
    {"tier": 0, "name": "Даром", "price": 0,
     "features": ["Натальная карта и таблицы", "Трактовки", "Камни-амулеты",
                  "Совместимость: процент, сферы и пять главных аспектов"]},
    {"tier": 1, "name": "Любопытная", "price": 149,
     "features": ["Всё бесплатное", "Металл и цвет к каждому амулету",
                  "Совместимость полностью: все аспекты и планеты в домах партнёра"]},
    {"tier": 2, "name": "Посвящённая", "price": 299,
     "features": ["Всё из «Любопытной»", "Символы, печати планет и руны",
                  "День недели и рука для ношения"]},
    {"tier": 3, "name": "Во всеоружии", "price": 499,
     "features": ["Всё из «Посвящённой»", "Где купить: подборка под твою карту"]},
]


class BillingError(Exception):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def user_tier(user_id: int | None) -> int:
    """Действующий уровень: максимум среди неистёкших подписок, 0 — если их нет."""
    if not user_id:
        return 0
    with tx() as conn:
        row = q1(conn, "SELECT MAX(tier) AS t FROM subscriptions WHERE user_id = ? AND expires_at > ?",
                 (user_id, _now()))
    return int(row["t"] or 0) if row else 0


def active_subscription(user_id: int) -> dict | None:
    with tx() as conn:
        return q1(conn, """SELECT tier, expires_at FROM subscriptions
                            WHERE user_id = ? AND expires_at > ? ORDER BY tier DESC, expires_at DESC
                            LIMIT 1""", (user_id, _now()))


def pay(user_id: int, tier: int) -> int:
    """Оплатить уровень (демо). Возвращает id платежа.

    Если уже есть подписка того же уровня — продлеваем от её окончания, а не от сегодня.
    """
    if tier not in (1, 2, 3):
        raise BillingError("Нет такого уровня")
    if not settings.payments_demo:
        raise BillingError("Оплата пока недоступна")
    price = TIERS[tier]["price"]
    now = datetime.now(timezone.utc).replace(microsecond=0)
    with tx() as conn:
        payment_id = ex(conn, """INSERT INTO payments (user_id, tier, amount_rub, provider, status)
                                  VALUES (?, ?, ?, 'demo', 'paid')""", (user_id, tier, price))
        cur = q1(conn, """SELECT MAX(expires_at) AS e FROM subscriptions
                           WHERE user_id = ? AND tier = ? AND expires_at > ?""",
                 (user_id, tier, now.strftime("%Y-%m-%d %H:%M:%S")))
        start = datetime.strptime(cur["e"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc) \
            if cur and cur["e"] else now
        ex(conn, "INSERT INTO subscriptions (user_id, tier, starts_at, expires_at) VALUES (?, ?, ?, ?)",
           (user_id, tier, start.strftime("%Y-%m-%d %H:%M:%S"),
            (start + timedelta(days=PERIOD_DAYS)).strftime("%Y-%m-%d %H:%M:%S")))
    return payment_id
