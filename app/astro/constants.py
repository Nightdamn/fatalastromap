"""Справочники астрологии: знаки, точки карты, аспекты, орбисы, достоинства планет.

Методика — как на geocult.ru (см. docs/ASTRO_METHOD.md). Здесь только данные,
никакой логики: чтобы поменять орбис или добавить точку, достаточно поправить таблицу.
"""
from __future__ import annotations

import swisseph as swe

# Знаки зодиака по порядку, от 0° Овна. Глифы с U+FE0E, чтобы телефоны не рисовали эмодзи.
SIGNS = [
    # key,         название,     в родительном («в Овне»), глиф,          стихия
    ("aries",       "Овен",       "в Овне",       "\u2648\ufe0e", "fire"),
    ("taurus",      "Телец",      "в Тельце",     "\u2649\ufe0e", "earth"),
    ("gemini",      "Близнецы",   "в Близнецах",  "\u264a\ufe0e", "air"),
    ("cancer",      "Рак",        "в Раке",       "\u264b\ufe0e", "water"),
    ("leo",         "Лев",        "во Льве",      "\u264c\ufe0e", "fire"),
    ("virgo",       "Дева",       "в Деве",       "\u264d\ufe0e", "earth"),
    ("libra",       "Весы",       "в Весах",      "\u264e\ufe0e", "air"),
    ("scorpio",     "Скорпион",   "в Скорпионе",  "\u264f\ufe0e", "water"),
    ("sagittarius", "Стрелец",    "в Стрельце",   "\u2650\ufe0e", "fire"),
    ("capricorn",   "Козерог",    "в Козероге",   "\u2651\ufe0e", "earth"),
    ("aquarius",    "Водолей",    "в Водолее",    "\u2652\ufe0e", "air"),
    ("pisces",      "Рыбы",       "в Рыбах",      "\u2653\ufe0e", "water"),
]
SIGN_KEYS = [s[0] for s in SIGNS]

# Точки карты: key, swisseph-номер, название, глиф, орбис (°), личная ли планета.
# Орбисы geocult: Солнце и Луна 8°, Лилит 3°, остальные 6°.
POINTS = [
    ("sun",     swe.SUN,       "Солнце",   "\u2609", 8.0, True),
    ("moon",    swe.MOON,      "Луна",     "\u263d", 8.0, True),
    ("mercury", swe.MERCURY,   "Меркурий", "\u263f", 6.0, True),
    ("venus",   swe.VENUS,     "Венера",   "\u2640", 6.0, True),
    ("mars",    swe.MARS,      "Марс",     "\u2642", 6.0, True),
    ("jupiter", swe.JUPITER,   "Юпитер",   "\u2643", 6.0, False),
    ("saturn",  swe.SATURN,    "Сатурн",   "\u2644", 6.0, False),
    ("uranus",  swe.URANUS,    "Уран",     "\u2645", 6.0, False),
    ("neptune", swe.NEPTUNE,   "Нептун",   "\u2646", 6.0, False),
    ("pluto",   swe.PLUTO,     "Плутон",   "\u2647", 6.0, False),
    ("node",    swe.TRUE_NODE, "Северный узел", "\u260a", 6.0, False),
    ("south_node", None,       "Южный узел", "\u260b", 6.0, False),   # всегда напротив Северного
    ("lilith",  swe.MEAN_APOG, "Лилит",    "\u26b8", 3.0, False),
    ("selena",  None,          "Селена",   "", 3.0, False),            # Белая Луна, см. calc.selena_lon
    ("chiron",  swe.CHIRON,    "Хирон",    "\u26b7", 6.0, False),
]
# Фиктивные и производные точки: не планеты, без достоинств и без «ретроградности».
FICTIVE = {"node", "south_node", "lilith", "selena"}
# Точки с отдельными разделами после планет — в порядке geocult: Хирон, Лилит, Селена, узлы.
KARMIC = ["chiron", "lilith", "selena", "node", "south_node"]
POINT_BY_KEY = {p[0]: p for p in POINTS}
# Десять планет: для них трактовки «в знаке», «в доме» и достоинства.
PLANETS = [p[0] for p in POINTS[:10]]

# Углы карты (тоже участвуют в аспектах).
ANGLES = [
    ("asc", "Асцендент", "Asc", 6.0),
    ("mc",  "Середина неба", "MC", 6.0),
]

# Мажорные аспекты: key, название, угол, характер.
#   soft — гармоничный, hard — напряжённый, neutral — зависит от участников (соединение).
ASPECTS = [
    ("conjunction", "соединение", 0,   "neutral", "\u260c"),
    ("sextile",     "секстиль",   60,  "soft",    "\u26b9"),
    ("square",      "квадрат",    90,  "hard",    "\u25a1"),
    ("trine",       "трин",       120, "soft",    "\u25b3"),
    ("opposition",  "оппозиция",  180, "hard",    "\u260d"),
]
ASPECT_BY_KEY = {a[0]: a for a in ASPECTS}

# Управители знаков — современная схема geocult (российская школа): высшие планеты управляют
# Скорпионом, Водолеем, Рыбами, классический управитель остаётся вторым; у Плутона вторая
# обитель — Овен (школа Глобы). Таблица: https://geocult.ru/natalnaya-karta/sila-planet
RULERS = {
    "aries": ["mars", "pluto"],
    "taurus": ["venus"],
    "gemini": ["mercury"],
    "cancer": ["moon"],
    "leo": ["sun"],
    "virgo": ["mercury"],
    "libra": ["venus"],
    "scorpio": ["pluto", "mars"],
    "sagittarius": ["jupiter"],
    "capricorn": ["saturn"],
    "aquarius": ["uranus", "saturn"],
    "pisces": ["neptune", "jupiter"],
}

# Экзальтация. Для Меркурия берём классику (Дева), а не вариант geocult (Водолей) —
# на самом сайте по этому поводу разногласия. Высшие планеты — как в таблице geocult.
EXALTATION = {
    "sun": "aries",
    "moon": "taurus",
    "mercury": "virgo",
    "venus": "pisces",
    "mars": "capricorn",
    "jupiter": "cancer",
    "saturn": "libra",
    "uranus": "scorpio",
    "neptune": "cancer",
    "pluto": "leo",
}

# Дома, в которых планета считается ослабленной (geocult, «камни по натальной карте»).
WEAK_HOUSES = {
    "sun": {6, 8, 12},
    "mercury": {6, 8, 12},
    "jupiter": {6, 8, 12},
    "venus": {6, 8},
    "saturn": {8, 12},
}
COMBUST_ORB = 4.0     # ближе 4° к Солнцу — планета «сожжена»


def opposite_sign(sign: str) -> str:
    return SIGN_KEYS[(SIGN_KEYS.index(sign) + 6) % 12]


def dignity(planet: str, sign: str) -> str | None:
    """Достоинство планеты в знаке: rulership, exaltation, detriment, fall или None."""
    if planet in RULERS.get(sign, []):
        return "rulership"
    if EXALTATION.get(planet) == sign:
        return "exaltation"
    if planet in RULERS.get(opposite_sign(sign), []):
        return "detriment"
    if planet in EXALTATION and opposite_sign(EXALTATION[planet]) == sign:
        return "fall"
    return None


DIGNITY_NAMES = {
    "rulership": "в обители",
    "exaltation": "в экзальтации",
    "detriment": "в изгнании",
    "fall": "в падении",
}
