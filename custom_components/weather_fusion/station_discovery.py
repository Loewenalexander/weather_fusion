"""Automatische Zuordnung von Sensor-Entitäten zu Wetterstations-Werten.

Reines Python (keine HA-Imports). Funktioniert für jede Station, die als
HA-Entitäten vorliegt – egal ob per Zigbee, WLAN/Ecowitt, Matter, MQTT usw.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# Variablen, die der Fusionskern kennt (Reihenfolge = Anzeige im Dialog)
STATION_VARS = (
    "temperature",
    "humidity",
    "pressure",
    "wind_speed",
    "wind_gust",
    "wind_bearing",
    "rain_rate",
    "rain_total",
    "rain_24h",
    "radiation",
    "illuminance",
)

_BAD_WORDS = re.compile(
    r"dew|taupunkt|feels|apparent|gef(ü|u)hlt|indoor|innen|battery|batterie|"
    r"\bmin\b|\bmax\b|_min|_max|average|_avg|trend|forecast|vorhersage|heat_index|"
    r"windchill|wind_chill|lqi|linkquality|rssi|voltage|spannung|capacitor|kapazit",
    re.I,
)


@dataclass
class EntityInfo:
    entity_id: str
    device_class: str | None = None
    unit: str | None = None
    name: str = ""
    translation_key: str | None = None
    device_id: str | None = None


def _text(e: EntityInfo) -> str:
    return f"{e.entity_id} {e.name} {e.translation_key or ''}".lower().replace("-", "_")


def classify(e: EntityInfo) -> str | None:
    """Welcher Stationswert ist diese Entität (oder None)?"""
    t = _text(e)
    dc = (e.device_class or "").lower()
    u = (e.unit or "").replace(" ", "")
    if _BAD_WORDS.search(t):
        return None
    if dc == "temperature" or u in ("°C", "°F"):
        return "temperature"
    if dc == "humidity" or (u == "%" and re.search(r"humid|feucht", t)):
        return "humidity"
    if dc in ("pressure", "atmospheric_pressure") or u.lower() in ("hpa", "mbar", "kpa", "inhg", "pa", "mmhg"):
        return "pressure"
    if dc == "irradiance" or u in ("W/m²", "W/m2"):
        return "radiation"
    if dc == "illuminance" or u.lower() in ("lx", "lux"):
        return "illuminance"
    if dc == "precipitation_intensity" or u.lower() in ("mm/h", "in/h"):
        return "rain_rate"
    if re.search(r"gust|b(ö|o)e", t):
        return "wind_gust"
    if dc == "wind_speed" or (u.lower() in ("km/h", "m/s", "mph", "kn", "kt") and re.search(r"wind", t)):
        return "wind_speed"
    if dc == "wind_direction" or (u == "°" and re.search(r"wind|bearing|richtung|direction", t)):
        return "wind_bearing"
    if dc == "precipitation" or (u.lower() in ("mm", "in") and re.search(r"rain|regen|precip|niederschlag", t)):
        if re.search(r"24h|24_h|day_24|last_24", t):
            return "rain_24h"
        if re.search(r"today|heute|daily|hourly|weekly|monthly|yearly|event", t):
            return None
        return "rain_total"
    return None


def _score(e: EntityInfo) -> int:
    t = _text(e)
    s = 0
    if "station" in t or "ws90" in t or "weather" in t or "wetter" in t:
        s += 2
    if e.entity_id.endswith(("_temperature", "_humidity", "_pressure", "_wind_speed", "_wind_direction")):
        s += 1
    if "outdoor" in t or "außen" in t or "aussen" in t:
        s += 3
    return s


def guess_mapping(infos: list[EntityInfo]) -> dict[str, str]:
    """Beste Zuordnung Variable -> entity_id."""
    best: dict[str, tuple[int, str]] = {}
    for e in infos:
        if not e.entity_id.startswith("sensor."):
            continue
        var = classify(e)
        if not var:
            continue
        sc = _score(e)
        if var not in best or sc > best[var][0]:
            best[var] = (sc, e.entity_id)
    return {v: eid for v, (_, eid) in best.items()}


def candidate_devices(infos: list[EntityInfo]) -> dict[str, list[EntityInfo]]:
    """Geräte, die nach Wetterstation aussehen (Temperatur plus mindestens ein weiterer Wert)."""
    by_dev: dict[str, list[EntityInfo]] = {}
    for e in infos:
        if e.device_id:
            by_dev.setdefault(e.device_id, []).append(e)
    out: dict[str, list[EntityInfo]] = {}
    for dev, ents in by_dev.items():
        m = guess_mapping(ents)
        extra = set(m) & {"humidity", "pressure", "wind_speed", "wind_bearing", "rain_rate", "rain_total"}
        if "temperature" in m and extra or len(extra) >= 2:
            out[dev] = ents
    return out
