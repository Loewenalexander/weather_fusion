"""Plausibilitätsprüfung für Station und Anbieter (reines Python)."""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from datetime import datetime

from .models import FusionParams, HourPoint, StationReading
from .units import reduce_pressure

# Physikalische Grenzen (Druck auf Meereshöhe)
LIMITS: dict[str, tuple[float, float]] = {
    "temperature": (-60.0, 60.0),
    "humidity": (0.0, 100.0),
    "pressure": (850.0, 1090.0),
    "wind_speed": (0.0, 250.0),
    "wind_gust": (0.0, 350.0),
    "wind_bearing": (0.0, 360.0),
    "cloud_cover": (0.0, 100.0),
    "precipitation": (0.0, 200.0),
    "precip_prob": (0.0, 100.0),
    "radiation": (0.0, 1500.0),
    "uv_index": (0.0, 25.0),
    "visibility": (0.0, 200.0),
    "rain_rate": (0.0, 300.0),
    "rain_total": (0.0, 1.0e7),
    "rain_24h": (0.0, 1000.0),
    "rain_detected": (0.0, 1.0),
}
RAW_PRESSURE_LIMITS = (500.0, 1090.0)  # Stationsdruck absolut (bis ~5000 m)

# Toleranz für Ausreisser-Erkennung zwischen Anbietern
OUTLIER_TOL: dict[str, float] = {
    "temperature": 4.0,
    "humidity": 25.0,
    "pressure": 6.0,
    "wind_speed": 25.0,
    "wind_gust": 40.0,
    "cloud_cover": 60.0,
    "radiation": 400.0,
}
# Maximal plausible Änderungsrate je Stunde (Sprungerkennung Station)
MAX_RATE_PER_H: dict[str, tuple[float, float]] = {
    # var: (Rate pro Stunde, Mindest-Toleranz)
    "temperature": (15.0, 3.0),
    "humidity": (60.0, 15.0),
    "pressure": (8.0, 2.0),
}


def in_range(var: str, value: float | None) -> bool:
    if value is None:
        return False
    lo, hi = LIMITS.get(var, (float("-inf"), float("inf")))
    return lo <= value <= hi


def clean_point(p: HourPoint) -> HourPoint:
    """Unplausible Anbieterwerte entfernen, Böen >= Wind erzwingen."""
    for var in (
        "temperature", "humidity", "pressure", "wind_speed", "wind_gust",
        "wind_bearing", "cloud_cover", "precipitation", "precip_prob", "radiation",
        "uv_index", "visibility",
    ):
        v = getattr(p, var)
        if v is not None and not in_range(var, v):
            if var == "wind_bearing" and -360.0 <= v < 0:
                setattr(p, var, v % 360.0)
            else:
                setattr(p, var, None)
    if p.wind_gust is not None and p.wind_speed is not None and p.wind_gust < p.wind_speed:
        p.wind_gust = p.wind_speed
    return p


def filter_outliers(
    values: dict[str, float], tol: float, ref: float | None = None
) -> tuple[dict[str, float], set[str]]:
    """Ausreisser unter den Anbieterwerten entfernen.

    >= 3 Werte: Median/MAD. 2 Werte, die um mehr als 2*tol auseinanderliegen:
    mit Referenz (Station) gewinnt der nähere, ohne Referenz bleiben beide.
    """
    if len(values) < 2:
        return dict(values), set()
    vals = list(values.values())
    if len(values) >= 3:
        med = statistics.median(vals)
        mad = statistics.median(abs(v - med) for v in vals) * 1.4826
        limit = max(3.0 * mad, tol)
        bad = {k for k, v in values.items() if abs(v - med) > limit}
        return {k: v for k, v in values.items() if k not in bad}, bad
    (ka, a), (kb, b) = values.items()
    if abs(a - b) > 2 * tol and ref is not None:
        drop = ka if abs(a - ref) > abs(b - ref) else kb
        return {k: v for k, v in values.items() if k != drop}, {drop}
    return dict(values), set()


@dataclass
class StationCheck:
    values: dict[str, float] = field(default_factory=dict)  # nur plausible Werte
    flags: dict[str, str] = field(default_factory=dict)  # ok|missing|stale|range|jump|deviates|unresolved


def check_station(
    reading: StationReading | None,
    params: FusionParams,
    configured: set[str],
    ens_now: dict[str, float | None],
    prev_ok: dict[str, tuple[float, datetime]],
    now: datetime,
    pressure_mode: str | None,
) -> StationCheck:
    """Stationswerte prüfen. Rückgabe: nur brauchbare Werte (Druck auf Meereshöhe)."""
    res = StationCheck()
    vals = dict(reading.values) if reading else {}
    ages = dict(reading.ages_s) if reading else {}

    # Beleuchtungsstärke -> Strahlung (Näherung), falls keine Strahlung vorhanden
    if "radiation" not in vals and "illuminance" in vals:
        vals["radiation"] = vals["illuminance"] / params.illuminance_lux_per_wm2
        ages["radiation"] = ages.get("illuminance", 0.0)
    if "illuminance" in configured and "radiation" not in configured:
        configured = (configured - {"illuminance"}) | {"radiation"}

    for var in sorted(configured | set(vals)):
        if var == "illuminance":
            continue
        v = vals.get(var)
        if v is None:
            res.flags[var] = "missing"
            continue
        max_age = params.max_age_min.get(var, 180.0) * 60.0
        if ages.get(var, 0.0) > max_age:
            res.flags[var] = "stale"
            continue

        if var == "pressure":
            if pressure_mode is None and params.elevation >= 50.0:
                res.flags[var] = "unresolved"  # absolut oder auf Meereshöhe? noch unklar
                continue
            lo, hi = RAW_PRESSURE_LIMITS if pressure_mode == "absolute" else LIMITS["pressure"]
            if not (lo <= v <= hi):
                res.flags[var] = "range"
                continue
            if pressure_mode == "absolute":
                t = vals.get("temperature")
                t = t if (t is not None and in_range("temperature", t)) else 10.0
                v = reduce_pressure(v, t, params.elevation)
            if not in_range("pressure", v):
                res.flags[var] = "range"
                continue
        elif not in_range(var, v):
            res.flags[var] = "range"
            continue

        # Sprungerkennung gegenüber letztem guten Wert
        if var in MAX_RATE_PER_H and var in prev_ok:
            pv, pt = prev_ok[var]
            dt_h = (now - pt).total_seconds() / 3600.0
            if 0 < dt_h < 6.0:
                rate, floor_tol = MAX_RATE_PER_H[var]
                if abs(v - pv) > max(floor_tol, rate * dt_h):
                    res.flags[var] = "jump"
                    continue

        # Abweichung zum Anbieter-Mittel
        ens = ens_now.get(var)
        thr = {
            "temperature": params.dev_temperature,
            "humidity": params.dev_humidity,
            "pressure": params.dev_pressure,
        }.get(var)
        if ens is not None and thr is not None and abs(v - ens) > thr:
            res.flags[var] = "deviates"
            continue

        res.flags[var] = "ok"
        res.values[var] = v

    # Konsistenz: Böe >= Wind
    if "wind_gust" in res.values and "wind_speed" in res.values:
        res.values["wind_gust"] = max(res.values["wind_gust"], res.values["wind_speed"])
    return res


def resolve_pressure_mode(
    raw_pressure: float | None,
    temp_c: float | None,
    ens_pressure: float | None,
    params: FusionParams,
    current: str | None,
) -> str | None:
    """Ist der Stationsdruck absolut (Stationshöhe) oder schon auf Meereshöhe?"""
    if params.pressure_mode in ("absolute", "msl"):
        return params.pressure_mode
    if current:
        return current
    if raw_pressure is None or ens_pressure is None:
        return None
    t = temp_c if (temp_c is not None and in_range("temperature", temp_c)) else 10.0
    d_abs = abs(reduce_pressure(raw_pressure, t, params.elevation) - ens_pressure)
    d_msl = abs(raw_pressure - ens_pressure)
    if abs(d_abs - d_msl) < 5.0:  # Höhe zu klein, um zu unterscheiden
        return "msl" if params.elevation < 50 else None
    return "absolute" if d_abs < d_msl else "msl"
