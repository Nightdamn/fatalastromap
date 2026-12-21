"""Совместимость (синастрия) мужчины и женщины. Чистые функции, без базы и сети.

- cross_aspects: аспекты «его точка → её точка» (направление важно: его Марс к её Венере
  не то же самое, что её Марс к его Венере);
- overlays: в какие дома партнёра попадают планеты;
- score: оценка по четырём сферам и общий процент.
Методика и веса — docs/SYNASTRY.md.
"""
from __future__ import annotations

from .astro.calc import angle_between, house_of
from .astro.constants import ASPECTS

# Точки, которые сравниваем, и для которых есть трактовки syn.<его>.<тип>.<её>.
SYN_POINTS = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "asc"]
OVERLAY_PLANETS = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn"]
ORB = {"sun": 8.0, "moon": 8.0, "asc": 6.0}          # остальные — 6°
TYPE_OF = {"conjunction": "conj", "sextile": "soft", "trine": "soft", "square": "hard", "opposition": "hard"}
TYPE_NAME = {"conj": "соединение", "soft": "гармоничный аспект", "hard": "напряжённый аспект"}

# Сферы совместимости в отношениях (он → она): какие пары планет в них работают и с каким весом.
SPHERES = {
    "attraction": {"name": "Притяжение", "pairs": {
        ("mars", "venus"): 3, ("venus", "mars"): 3, ("sun", "venus"): 1.5, ("venus", "sun"): 1.5,
        ("mars", "moon"): 1.5, ("moon", "mars"): 1.5, ("mars", "mars"): 1, ("venus", "venus"): 1,
        ("asc", "venus"): 1, ("venus", "asc"): 1, ("asc", "mars"): 1, ("mars", "asc"): 1}},
    "emotions": {"name": "Эмоции", "pairs": {
        ("moon", "moon"): 2.5, ("sun", "moon"): 3, ("moon", "sun"): 3, ("moon", "venus"): 2, ("venus", "moon"): 2,
        ("saturn", "moon"): 1.5, ("moon", "saturn"): 1.5, ("asc", "moon"): 1, ("moon", "asc"): 1}},
    "communication": {"name": "Общение", "pairs": {
        ("mercury", "mercury"): 3, ("sun", "mercury"): 1.5, ("mercury", "sun"): 1.5, ("moon", "mercury"): 1.5,
        ("mercury", "moon"): 1.5, ("mercury", "jupiter"): 1, ("jupiter", "mercury"): 1, ("mercury", "venus"): 1,
        ("venus", "mercury"): 1}},
    "longterm": {"name": "Надёжность на долгий срок", "pairs": {
        ("sun", "moon"): 2, ("moon", "sun"): 2, ("saturn", "sun"): 2, ("sun", "saturn"): 2,
        ("saturn", "moon"): 2, ("moon", "saturn"): 2, ("saturn", "venus"): 2, ("venus", "saturn"): 2,
        ("jupiter", "sun"): 1.5, ("sun", "jupiter"): 1.5, ("jupiter", "venus"): 1.5, ("venus", "jupiter"): 1.5,
        ("jupiter", "moon"): 1, ("moon", "jupiter"): 1}},
}
SPHERE_WEIGHT = {"attraction": 1.0, "emotions": 1.2, "communication": 0.8, "longterm": 1.2}

# Деловая совместимость: пол любой, направление не важно — пары неупорядоченные.
BUSINESS_SPHERES = {
    "communication": {"name": "Общение и решения", "pairs": {
        ("mercury", "mercury"): 3, ("sun", "mercury"): 1.5, ("mercury", "moon"): 1, ("mercury", "jupiter"): 1.5,
        ("mercury", "saturn"): 1.5, ("mercury", "mars"): 1}},
    "trust": {"name": "Доверие и надёжность", "pairs": {
        ("sun", "saturn"): 2.5, ("moon", "saturn"): 1.5, ("mercury", "saturn"): 1.5, ("saturn", "saturn"): 2,
        ("jupiter", "saturn"): 1.5, ("sun", "moon"): 1.5, ("moon", "moon"): 1}},
    "goals": {"name": "Общие цели и рост", "pairs": {
        ("sun", "sun"): 2, ("sun", "jupiter"): 2.5, ("jupiter", "jupiter"): 1.5, ("sun", "mars"): 1.5,
        ("mars", "jupiter"): 1.5, ("venus", "jupiter"): 1, ("sun", "asc"): 1}},
    "pace": {"name": "Темп и конфликты", "pairs": {
        ("mars", "mars"): 3, ("sun", "mars"): 2, ("mars", "saturn"): 2, ("mercury", "mars"): 1.5,
        ("moon", "mars"): 1.5, ("mars", "asc"): 1}},
}
BUSINESS_WEIGHT = {"communication": 1.0, "trust": 1.3, "goals": 1.0, "pace": 0.9}
KINDS = {"love": (SPHERES, SPHERE_WEIGHT), "business": (BUSINESS_SPHERES, BUSINESS_WEIGHT)}


def pair_key(a: str, b: str) -> tuple[str, str]:
    """Неупорядоченная пара в порядке SYN_POINTS — ключ деловых сфер и текстов bus.*."""
    return (a, b) if SYN_POINTS.index(a) <= SYN_POINTS.index(b) else (b, a)


def _weight(asp: dict, spheres: dict, sphere: str, kind: str) -> float:
    pairs = spheres[sphere]["pairs"]
    if kind == "business":
        return pairs.get(pair_key(asp["his"], asp["her"]), 0)
    return pairs.get((asp["his"], asp["her"]), 0)


def _points(chart: dict) -> dict[str, dict]:
    pts = {p["key"]: p for p in chart["points"] if p["key"] in SYN_POINTS}
    for a in chart["angles"]:
        if a["key"] == "asc":
            pts["asc"] = a
    return pts


def cross_aspects(his: dict, her: dict) -> list[dict]:
    """Аспекты между его и её точками. Порядок: по его точке, затем по её (как в натальной карте)."""
    hp, fp = _points(his), _points(her)
    result = []
    for hk in SYN_POINTS:
        for fk in SYN_POINTS:
            if hk not in hp or fk not in fp:
                continue
            dist = angle_between(hp[hk]["lon"], fp[fk]["lon"])
            limit = max(ORB.get(hk, 6.0), ORB.get(fk, 6.0))
            for key, name, angle, nature, glyph in ASPECTS:
                orb = abs(dist - angle)
                if orb <= limit:
                    result.append({"his": hk, "her": fk, "his_name": hp[hk]["name"], "her_name": fp[fk]["name"],
                                   "aspect": key, "aspect_name": name, "nature": nature, "type": TYPE_OF[key],
                                   "orb": round(orb, 2), "orb_text": f"{orb:.1f}".replace(".", ",") + "°",
                                   "tightness": 1 - orb / limit, "his_lon": hp[hk]["lon"], "her_lon": fp[fk]["lon"]})
                    break
    return result


def overlays(owner: dict, host: dict) -> list[dict]:
    """В какие дома host попадают планеты owner. Нужны дома host (известное время рождения)."""
    if not host["houses"]:
        return []
    cusps = [h["lon"] for h in host["houses"]]
    return [{"planet": p["key"], "name": p["name"], "house": house_of(p["lon"], cusps)}
            for p in owner["points"] if p["key"] in OVERLAY_PLANETS]


def _contribution(asp: dict, sphere: str, kind: str = "love") -> float:
    """Вклад аспекта в сферу. Гармоничные — плюс; напряжённые — минус, но в притяжении
    напряжение тоже даёт «искру»; соединения — плюс, кроме соединений с Сатурном вне долгосрочности
    и доверия (в деле Сатурн в соединении — это как раз надёжность)."""
    spheres = KINDS[kind][0]
    w = _weight(asp, spheres, sphere, kind)
    if not w:
        return 0.0
    strength = w * (0.5 + 0.5 * asp["tightness"])
    saturn = "saturn" in (asp["his"], asp["her"])
    if asp["type"] == "soft":
        return strength
    if asp["type"] == "hard":
        return strength * (0.4 if sphere == "attraction" else -0.8)
    if saturn and sphere not in ("longterm", "trust"):
        return -0.4 * strength
    return 0.8 * strength


def level(value: int) -> str:
    return "high" if value >= 65 else "mid" if value >= 40 else "low"


def score(aspects: list[dict], kind: str = "love") -> dict:
    """Оценки сфер (5–95) и общий процент совместимости. kind: love или business."""
    defs, weights = KINDS[kind]
    spheres = {}
    for key, meta in defs.items():
        total = sum(_contribution(a, key, kind) for a in aspects)
        value = int(round(max(5, min(95, 50 + 9 * total))))
        spheres[key] = {"key": key, "name": meta["name"], "value": value, "level": level(value)}
    percent = int(round(sum(spheres[k]["value"] * weights[k] for k in spheres) / sum(weights.values())))
    return {"spheres": list(spheres.values()), "percent": percent}


def top_aspects(aspects: list[dict], n: int = 5, kind: str = "love") -> list[dict]:
    """Главные аспекты для бесплатного уровня: самые весомые пары и самые точные орбисы."""
    spheres = KINDS[kind][0]

    def weight(a: dict) -> float:
        w = max((_weight(a, spheres, s, kind) for s in spheres), default=0)
        return (w or 0.5) * (0.5 + a["tightness"])
    return sorted(aspects, key=weight, reverse=True)[:n]
