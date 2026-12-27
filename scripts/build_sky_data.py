"""Собрать app/static/data/sky.json — звёзды и созвездия для режима «Небо».

Источник: данные проекта d3-celestial (Olaf Frohn, лицензия BSD-3, https://github.com/ofrohn/d3-celestial),
файлы stars.6.json, constellations.json, constellations.lines.json. Скачать их в одну папку и запустить:
  python scripts/build_sky_data.py <папка>
Координаты — экватор J2000 в градусах (RA 0–360, Dec). Прецессию к дате рождения считает static/js/sky.js.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

MAG_LIMIT = 5.0
# Самые яркие звёзды по номеру Hipparcos — подписи на русском.
NAMED = {32349: "Сириус", 30438: "Канопус", 69673: "Арктур", 91262: "Вега", 24608: "Капелла",
         24436: "Ригель", 37279: "Процион", 27989: "Бетельгейзе", 97649: "Альтаир", 21421: "Альдебаран",
         80763: "Антарес", 65474: "Спика", 37826: "Поллукс", 113368: "Фомальгаут", 102098: "Денеб",
         49669: "Регул", 11767: "Полярная", 36850: "Кастор"}
ZODIAC = ["Ari", "Tau", "Gem", "Cnc", "Leo", "Vir", "Lib", "Sco", "Oph", "Sgr", "Cap", "Aqr", "Psc"]


def ra(x: float) -> float:
    return round(x % 360, 2)


def main(src: Path, out: Path) -> None:
    stars, named = [], {}
    for f in json.loads((src / "stars.6.json").read_text(encoding="utf-8"))["features"]:
        mag = f["properties"]["mag"]
        if mag > MAG_LIMIT:
            continue
        lon, lat = f["geometry"]["coordinates"]
        if f["id"] in NAMED:
            named[len(stars)] = NAMED[f["id"]]
        stars.append([ra(lon), round(lat, 2), round(mag, 1)])
    lines = {}
    for f in json.loads((src / "constellations.lines.json").read_text(encoding="utf-8"))["features"]:
        lines[f["id"]] = [[[ra(a), round(b, 2)] for a, b in seg] for seg in f["geometry"]["coordinates"]]
    names = {}
    for f in json.loads((src / "constellations.json").read_text(encoding="utf-8"))["features"]:
        lon, lat = f["geometry"]["coordinates"]
        names[f["id"]] = [f["properties"]["ru"], ra(lon), round(lat, 2), int(f["properties"]["rank"])]
    data = {"credit": "Star and constellation data: d3-celestial, Copyright (c) 2015, Olaf Frohn, BSD-3-Clause",
            "stars": stars, "named": named, "lines": lines, "names": names, "zodiac": ZODIAC}
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{out}: звёзд {len(stars)}, созвездий {len(names)}, {out.stat().st_size // 1024} КБ")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(__file__).resolve().parents[1] / "app" / "static" / "data" / "sky.json")
