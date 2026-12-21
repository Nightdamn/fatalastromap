-- Пары для совместимости: его карта и её карта, своя ссылка /p/<slug>.
CREATE TABLE IF NOT EXISTS pairs (
    id         INTEGER PRIMARY KEY,
    slug       TEXT NOT NULL UNIQUE,
    user_id    INTEGER REFERENCES users(id) ON DELETE SET NULL,
    chart_m_id INTEGER NOT NULL REFERENCES charts(id) ON DELETE CASCADE,
    chart_f_id INTEGER NOT NULL REFERENCES charts(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS pairs_user ON pairs(user_id);
