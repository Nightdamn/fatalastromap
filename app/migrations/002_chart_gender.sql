-- Пол для обращения в текстах и гендерных трактовок: 'm', 'f' или NULL (старые карты).
ALTER TABLE charts ADD COLUMN gender TEXT CHECK (gender IN ('m', 'f'));
