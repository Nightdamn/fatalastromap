"""Подписки и доступ к амулетам по уровням — здесь деньги, поэтому тесты обязательны."""
from datetime import date, datetime, time

import pytest

from app import accounts, amulets, billing
from app.astro.calc import Birth, natal_chart
from app.db import q, tx


def _user(email):
    return accounts.register(email, "password123")


def test_no_subscription_is_tier_0():
    assert billing.user_tier(None) == 0
    assert billing.user_tier(_user("free@example.com")) == 0


def test_pay_sets_tier_and_records_payment():
    uid = _user("pay@example.com")
    billing.pay(uid, 2)
    assert billing.user_tier(uid) == 2
    with tx() as conn:
        pays = q(conn, "SELECT tier, amount_rub, status, provider FROM payments WHERE user_id = ?", (uid,))
    assert pays == [{"tier": 2, "amount_rub": billing.TIERS[2]["price"], "status": "paid", "provider": "demo"}]


def test_highest_active_tier_wins():
    uid = _user("multi@example.com")
    billing.pay(uid, 3)
    billing.pay(uid, 1)
    assert billing.user_tier(uid) == 3


def test_renewal_extends_from_current_expiry():
    uid = _user("renew@example.com")
    billing.pay(uid, 1)
    billing.pay(uid, 1)
    with tx() as conn:
        rows = q(conn, "SELECT starts_at, expires_at FROM subscriptions WHERE user_id = ? ORDER BY id", (uid,))
    assert rows[1]["starts_at"] == rows[0]["expires_at"]
    span = datetime.fromisoformat(rows[1]["expires_at"]) - datetime.fromisoformat(rows[0]["starts_at"])
    assert span.days == 60


def test_expired_subscription_gives_tier_0():
    uid = _user("expired@example.com")
    with tx() as conn:
        conn.execute("INSERT INTO subscriptions (user_id, tier, starts_at, expires_at) "
                     "VALUES (?, 3, '2020-01-01 00:00:00', '2020-01-31 00:00:00')", (uid,))
    assert billing.user_tier(uid) == 0


def test_invalid_tier_rejected():
    uid = _user("bad@example.com")
    for tier in (0, 4, -1):
        with pytest.raises(billing.BillingError):
            billing.pay(uid, tier)


# Карта, где точно есть что гармонизировать: Луна в Скорпионе (падение) на J2000.
CHART = natal_chart(Birth(date(2000, 1, 1), time(12, 0), 51.4779, 0.0, "Europe/London"))


def test_amulets_fields_by_tier():
    recs0 = amulets.recommend(CHART, 0)
    assert recs0, "на J2000 должны быть рекомендации (Луна в падении)"
    r = recs0[0]
    assert "stones" in r
    for closed in ("metal", "color", "symbol", "rune", "day", "hand", "shop"):
        assert closed not in r, f"{closed} не должен утекать на бесплатном уровне"
    assert r["locked"] == [1, 2, 3]

    r1 = amulets.recommend(CHART, 1)[0]
    assert "metal" in r1 and "symbol" not in r1 and r1["locked"] == [2, 3]

    r3 = amulets.recommend(CHART, 3)[0]
    assert all(k in r3 for k in ("metal", "symbol", "day", "shop")) and r3["locked"] == []


def test_amulets_include_debilitated_moon():
    planets = [r["planet"] for r in amulets.recommend(CHART, 0)]
    assert "moon" in planets


def test_password_hash_roundtrip():
    h = accounts.hash_password("секретный пароль")
    assert accounts.check_password("секретный пароль", h)
    assert not accounts.check_password("другой", h)


def test_register_validation():
    with pytest.raises(accounts.AuthError):
        accounts.register("not-an-email", "password123")
    with pytest.raises(accounts.AuthError):
        accounts.register("short@example.com", "123")
    _user("dup@example.com")
    with pytest.raises(accounts.AuthError):
        accounts.register("DUP@example.com", "password123")
