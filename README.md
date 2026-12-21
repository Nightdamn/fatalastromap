# Fatal Astro Map

Натальная карта с честными трактовками: [fatalastromap.online](https://fatalastromap.online).

Человек вводит дату, время и место рождения и получает:

- круг натальной карты;
- таблицы планет, домов и аспектов;
- трактовки ироничным голосом, в версии «прилично» или «без цензуры»;
- амулеты для слабых мест карты, подробнее по подписке.

Это учебный проект. Если ты только начинаешь программировать, всё нужное есть ниже.

## Как запустить у себя (Windows)

Понадобятся [Python 3.12+](https://www.python.org/downloads/) (при установке поставь галочку «Add python.exe to PATH») и [Git](https://git-scm.com/download/win).

Открой терминал (PowerShell) и выполни по очереди:

```powershell
git clone https://github.com/Nightdamn/fatalastromap.git
cd fatalastromap
python -m venv .venv                       # отдельное окружение для пакетов проекта
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m app.cli import-cities   # база городов, ~2 минуты, один раз
.venv\Scripts\uvicorn app.main:app --reload
```

Открой в браузере http://127.0.0.1:8000. С `--reload` сервер сам перезапускается, когда ты сохраняешь файл.

На macOS и Linux вместо `.venv\Scripts\` пиши `.venv/bin/`.

## Как проверить, что ничего не сломалось

```powershell
.venv\Scripts\python -m pytest                     # тесты
.venv\Scripts\python -m app.cli check-content      # проверка файлов с трактовками
```

## Где что лежит

| Папка или файл | Что внутри |
|---|---|
| `app/astro/` | Расчёт карты: положения планет, дома, аспекты, достоинства |
| `app/chart_svg.py` | Рисует круг карты в SVG |
| `app/texts.py` | Подбирает трактовки к карте |
| `app/amulets.py` | Подбирает амулеты |
| `app/accounts.py`, `app/billing.py` | Вход, подписки, демо-оплата |
| `app/web.py` | Страницы и формы сайта |
| `app/templates/`, `app/static/` | HTML-шаблоны, CSS и JS |
| `content/` | Тексты трактовок и данные амулетов (YAML) |
| `data/ephe/` | Файлы эфемерид Swiss Ephemeris |
| `tests/` | Тесты |
| `deploy/` | Всё для сервера |
| `docs/` | Документация, начинать с [docs/ROADMAP.md](docs/ROADMAP.md) |

## Документация

- [docs/ROADMAP.md](docs/ROADMAP.md) — что сделано и что дальше
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — как устроен код
- [docs/ASTRO_METHOD.md](docs/ASTRO_METHOD.md) — методика расчёта
- [docs/VOICE.md](docs/VOICE.md) — как писать трактовки
- [docs/AMULETS.md](docs/AMULETS.md) — как подбираются амулеты
- [docs/DEPLOY.md](docs/DEPLOY.md) — сервер и выкладка

## Лицензия

Код открыт под [AGPL-3.0](LICENSE): этого требует Swiss Ephemeris, на которой считается карта. Города взяты из [GeoNames](https://www.geonames.org/) (CC BY 4.0).
