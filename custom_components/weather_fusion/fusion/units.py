"""Einheiten, Umrechnungen und Hilfsformeln (reines Python)."""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

MS_TO_KMH = 3.6
MPH_TO_KMH = 1.609344
KN_TO_KMH = 1.852


def wind_to_kmh(value: float, unit: str | None) -> float:
    u = (unit or "km/h").lower().replace(" ", "")
    if u in ("m/s", "mps"):
        return value * MS_TO_KMH
    if u in ("mph", "mi/h"):
        return value * MPH_TO_KMH
    if u in ("kn", "kt", "knots", "kn."):
        return value * KN_TO_KMH
    return value  # km/h


def pressure_to_hpa(value: float, unit: str | None) -> float:
    u = (unit or "hPa").lower().replace(" ", "")
    if u == "pa":
        return value / 100.0
    if u == "kpa":
        return value * 10.0
    if u == "mbar":
        return value
    if u == "inhg":
        return value * 33.8639
    if u == "mmhg":
        return value * 1.33322
    return value  # hPa


def temp_to_c(value: float, unit: str | None) -> float:
    u = (unit or "°C").replace(" ", "")
    if u in ("°F", "F"):
        return (value - 32.0) * 5.0 / 9.0
    if u in ("K",):
        return value - 273.15
    return value


def precip_to_mm(value: float, unit: str | None) -> float:
    u = (unit or "mm").lower().replace(" ", "")
    if u in ("in", "inch", "inches"):
        return value * 25.4
    if u == "cm":
        return value * 10.0
    return value


def reduce_pressure(p_abs: float, temp_c: float, elevation_m: float) -> float:
    """Stationsdruck auf Meereshöhe reduzieren (barometrische Höhenformel)."""
    if elevation_m <= 0:
        return p_abs
    h = elevation_m
    return p_abs * (1.0 - 0.0065 * h / (temp_c + 0.0065 * h + 273.15)) ** -5.257


def dew_point(temp_c: float, rh: float) -> float | None:
    """Taupunkt nach Magnus (°C)."""
    if rh is None or rh <= 0:
        return None
    a, b = 17.62, 243.12
    gamma = math.log(rh / 100.0) + a * temp_c / (b + temp_c)
    return b * gamma / (a - gamma)


def apparent_temperature(temp_c: float, rh: float, wind_kmh: float) -> float:
    """Gefühlte Temperatur (Australian Apparent Temperature, Steadman)."""
    ws = wind_kmh / 3.6
    e = rh / 100.0 * 6.105 * math.exp(17.27 * temp_c / (237.7 + temp_c))
    return temp_c + 0.33 * e - 0.70 * ws - 4.00


def circ_mean(values: list[float], weights: list[float] | None = None) -> float | None:
    """Gewichtetes Kreismittel in Grad (für Windrichtung)."""
    if not values:
        return None
    w = weights or [1.0] * len(values)
    sx = sum(wi * math.cos(math.radians(v)) for v, wi in zip(values, w))
    sy = sum(wi * math.sin(math.radians(v)) for v, wi in zip(values, w))
    if abs(sx) < 1e-9 and abs(sy) < 1e-9:
        return values[0] % 360.0
    return math.degrees(math.atan2(sy, sx)) % 360.0


def circ_interp(a: float, b: float, f: float) -> float:
    """Interpolation zwischen zwei Winkeln über den kürzesten Weg."""
    d = ((b - a + 180.0) % 360.0) - 180.0
    return (a + d * f) % 360.0


def floor_hour(t: datetime) -> datetime:
    return t.replace(minute=0, second=0, microsecond=0)


def to_utc(t: datetime) -> datetime:
    if t.tzinfo is None:
        return t.replace(tzinfo=timezone.utc)
    return t.astimezone(timezone.utc)


# --- Sonnenstand (NOAA-Näherung, Genauigkeit ~0,1°, genügt für Tag/Nacht) ---
def sun_elevation(lat: float, lon: float, t: datetime) -> float:
    t = to_utc(t)
    doy = t.timetuple().tm_yday
    hours = t.hour + t.minute / 60.0 + t.second / 3600.0
    g = 2 * math.pi / 365.0 * (doy - 1 + (hours - 12) / 24.0)
    eqtime = 229.18 * (
        0.000075
        + 0.001868 * math.cos(g)
        - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2 * g)
        - 0.040849 * math.sin(2 * g)
    )
    decl = (
        0.006918
        - 0.399912 * math.cos(g)
        + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2 * g)
        + 0.000907 * math.sin(2 * g)
        - 0.002697 * math.cos(3 * g)
        + 0.00148 * math.sin(3 * g)
    )
    tst = (hours * 60.0 + eqtime + 4.0 * lon) % 1440.0
    ha = math.radians(tst / 4.0 - 180.0)
    la = math.radians(lat)
    cos_zen = math.sin(la) * math.sin(decl) + math.cos(la) * math.cos(decl) * math.cos(ha)
    return 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, cos_zen))))


def is_day(lat: float, lon: float, t: datetime) -> bool:
    return sun_elevation(lat, lon, t) > -0.833


def clear_sky_ghi(elevation_deg: float) -> float:
    """Globalstrahlung bei klarem Himmel (Haurwitz-Modell), W/m²."""
    if elevation_deg <= 0:
        return 0.0
    cz = math.sin(math.radians(elevation_deg))
    return 1098.0 * cz * math.exp(-0.057 / cz)


def clear_sky_uvi(elevation_deg: float) -> float:
    """UV-Index bei wolkenlosem Himmel, mittlere Ozonschicht (~300 DU).

    Näherung UVI ≈ 12,5 · sin(h)^2,42 (Allaart et al. 2004). Nur als
    Notbehelf gedacht, wenn kein Anbieter einen UV-Wert liefert.
    """
    if elevation_deg <= 0:
        return 0.0
    return 12.5 * math.sin(math.radians(elevation_deg)) ** 2.42


def cloud_factor(cloud_pct: float | None) -> float:
    """Strahlungsfaktor durch Bewölkung (Kasten-Czeplak); 1 = wolkenlos."""
    if cloud_pct is None:
        return 1.0
    return 1.0 - 0.75 * (max(0.0, min(100.0, cloud_pct)) / 100.0) ** 3.4


def sun_times(lat: float, lon: float, day, tz) -> tuple[datetime | None, datetime | None]:
    """Sonnenaufgang/-untergang (UTC) für ein lokales Datum, NOAA-Näherung.

    Rückgabe (None, None) bei Polartag/Polarnacht. Genauigkeit etwa ±1–2 min.
    """
    noon_local = datetime(day.year, day.month, day.day, 12, 0, tzinfo=tz)
    t0 = to_utc(noon_local)
    doy = t0.timetuple().tm_yday
    g = 2 * math.pi / 365.0 * (doy - 1)
    eqtime = 229.18 * (
        0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g)
    )
    decl = (
        0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
        - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    )
    lat_r = math.radians(lat)
    cos_h = (math.cos(math.radians(90.833)) - math.sin(lat_r) * math.sin(decl)) / (
        math.cos(lat_r) * math.cos(decl)
    )
    if cos_h > 1.0 or cos_h < -1.0:
        return None, None
    ha = math.degrees(math.acos(cos_h))
    utc_midnight = datetime(t0.year, t0.month, t0.day, tzinfo=timezone.utc)
    noon = utc_midnight + timedelta(minutes=720.0 - 4.0 * lon - eqtime)  # Sonnenhöchststand (UTC)
    while noon - t0 > timedelta(hours=12):  # auf den Tag des lokalen Mittags schieben
        noon -= timedelta(days=1)
    while t0 - noon > timedelta(hours=12):
        noon += timedelta(days=1)
    return noon - timedelta(minutes=4.0 * ha), noon + timedelta(minutes=4.0 * ha)


_NEW_MOON = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
_SYNODIC = 29.530588853
MOON_NAMES = (
    "new_moon", "waxing_crescent", "first_quarter", "waxing_gibbous",
    "full_moon", "waning_gibbous", "last_quarter", "waning_crescent",
)


def moon_phase(t: datetime) -> tuple[float, str]:
    """Mondphase als Anteil des Zyklus (0 = Neumond, 0,5 = Vollmond) und Name.

    Einfaches Mittelwert-Modell, Abweichung zur echten Phase bis etwa einen halben Tag.
    """
    days = (to_utc(t) - _NEW_MOON).total_seconds() / 86400.0
    frac = (days % _SYNODIC) / _SYNODIC
    return frac, MOON_NAMES[int((frac * 8) + 0.5) % 8]
