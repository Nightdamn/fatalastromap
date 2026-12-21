-- Базовая схема (миграция 1). Новые изменения — файлами app/migrations/NNN_*.sql.

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_admin      INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Карта сохраняется всегда (у гостя user_id пустой) — так у неё есть ссылка /c/<slug>.
CREATE TABLE IF NOT EXISTS charts (
    id         INTEGER PRIMARY KEY,
    slug       TEXT NOT NULL UNIQUE,
    user_id    INTEGER REFERENCES users(id) ON DELETE SET NULL,
    name       TEXT NOT NULL DEFAULT '',
    birth_date TEXT NOT NULL,           -- YYYY-MM-DD, местная дата
    birth_time TEXT,                    -- HH:MM местное; NULL = время неизвестно
    place      TEXT NOT NULL DEFAULT '',
    lat        REAL NOT NULL,
    lon        REAL NOT NULL,
    tz         TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS charts_user ON charts(user_id);

-- Подписки. Уровень пользователя = максимальный tier среди действующих.
CREATE TABLE IF NOT EXISTS subscriptions (
    id         INTEGER PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tier       INTEGER NOT NULL CHECK (tier BETWEEN 1 AND 3),
    starts_at  TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS subs_user ON subscriptions(user_id, expires_at);

-- Платежи. Пока только демо (provider = 'demo'); настоящая касса добавит свой provider.
CREATE TABLE IF NOT EXISTS payments (
    id         INTEGER PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tier       INTEGER NOT NULL,
    amount_rub INTEGER NOT NULL,
    provider   TEXT NOT NULL,
    status     TEXT NOT NULL CHECK (status IN ('pending', 'paid', 'failed', 'refunded')),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Города GeoNames (cities1000, лицензия CC BY 4.0). Заполняет: python -m app.cli import-cities
CREATE TABLE IF NOT EXISTS cities (
    id         INTEGER PRIMARY KEY,     -- geonameid
    name       TEXT NOT NULL,           -- по-русски, если есть, иначе латиницей
    name_en    TEXT NOT NULL,
    region     TEXT NOT NULL DEFAULT '',
    country    TEXT NOT NULL,           -- код страны ISO
    lat        REAL NOT NULL,
    lon        REAL NOT NULL,
    tz         TEXT NOT NULL,
    population INTEGER NOT NULL DEFAULT 0,
    key_ru     TEXT NOT NULL,           -- для поиска: нижний регистр, ё→е
    key_en     TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS cities_key_ru ON cities(key_ru);
CREATE INDEX IF NOT EXISTS cities_key_en ON cities(key_en);
