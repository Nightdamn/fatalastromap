-- Тип пары: love (он и она; chart_m_id — он, chart_f_id — она) или business
-- (любые две карты; chart_m_id — первый партнёр, chart_f_id — второй).
ALTER TABLE pairs ADD COLUMN kind TEXT NOT NULL DEFAULT 'love' CHECK (kind IN ('love', 'business'));
