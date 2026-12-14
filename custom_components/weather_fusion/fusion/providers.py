"""Parser für Anbieter-Antworten (reines Python, testbar mit Fixtures).

Alle Parser liefern HourPoint-Listen in UTC mit den Einheiten des Kerns.
Intervallgrössen (Niederschlag, Strahlung, Böen) werden auf den *Beginn*
der Stunde ausgerichtet.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any

from .models import HourPoint
from .units import (
    MS_TO_KMH,
    circ_interp,
    cloud_factor,
    precip_to_mm,
    pressure_to_hpa,
    temp_to_c,
    wind_to_kmh,
)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_HOURLY = (
    "temperature_2m,relative_humidity_2m,precipitation,precipitation_probability,"
    "pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m,cloud_cover,"
    "weather_code,shortwave_radiation,uv_index,visibility"
)
METNO_URL = "https://api.met.no/weatherapi/locationforecast/2.0/complete"  # "complete" enthält den UV-Index
BRIGHTSKY_URL = "https://api.brightsky.dev/weather"

# Open-Meteo-Modelle je Anbieter-Schlüssel (None = best_match)
OPEN_METEO_MODELS: dict[str, str | None] = {
    "open_meteo": None,
    "open_meteo_icon": "icon_seamless",
    "open_meteo_ecmwf": "ecmwf_ifs025",
}

# WMO-Wettercode -> HA-Zustand (Tag/Nacht wird später angepasst)
WMO_TO_HA: dict[int, str] = {
    0: "sunny", 1: "sunny", 2: "partlycloudy", 3: "cloudy",
    45: "fog", 48: "fog",
    51: "rainy", 53: "rainy", 55: "rainy", 56: "snowy-rainy", 57: "snowy-rainy",
    61: "rainy", 63: "rainy", 65: "pouring", 66: "snowy-rainy", 67: "snowy-rainy",
    71: "snowy", 73: "snowy", 75: "snowy", 77: "snowy",
    80: "rainy", 81: "rainy", 82: "pouring", 85: "snowy", 86: "snowy",
    95: "lightning-rainy", 96: "lightning-rainy", 99: "lightning-rainy",
}

BRIGHTSKY_ICON_TO_HA: dict[str, str] = {
    "clear-day": "sunny", "clear-night": "sunny",
    "partly-cloudy-day": "partlycloudy", "partly-cloudy-night": "partlycloudy",
    "cloudy": "cloudy", "fog": "fog", "wind": "windy",
    "rain": "rainy", "sleet": "snowy-rainy", "snow": "snowy",
    "hail": "hail", "thunderstorm": "lightning-rainy",
}


def _f(v: Any) -> float | None:
    """Zahl oder None; NaN/Inf zählen als fehlend."""
    if v is None or isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _parse_time(s: str) -> datetime:
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)


def symbol_to_ha(symbol: str | None) -> str | None:
    """MET-Norway-Symbolcode (z. B. 'lightrainshowers_day') -> HA-Zustand."""
    if not symbol:
        return None
    s = symbol.split("_")[0]
    if "thunder" in s:
        return "lightning-rainy" if ("rain" in s or "sleet" in s) else "lightning"
    if "sleet" in s:
        return "snowy-rainy"
    if "snow" in s:
        return "snowy"
    if "heavyrain" in s:
        return "pouring"
    if "rain" in s:
        return "rainy"
    return {
        "clearsky": "sunny", "fair": "sunny", "partlycloudy": "partlycloudy",
        "cloudy": "cloudy", "fog": "fog",
    }.get(s)


# ---------------------------------------------------------------- Open-Meteo
def open_meteo_params(lat: float, lon: float, elevation: float | None, model: str | None) -> dict[str, str]:
    params = {
        "latitude": f"{lat:.4f}",
        "longitude": f"{lon:.4f}",
        "hourly": OPEN_METEO_HOURLY,
        "timezone": "UTC",
        "forecast_days": "7",
        "past_days": "1",
        "wind_speed_unit": "kmh",
        "temperature_unit": "celsius",
        "precipitation_unit": "mm",
    }
    if elevation is not None:
        params["elevation"] = f"{elevation:.0f}"
    if model:
        params["models"] = model
    return params


def parse_open_meteo(data: dict[str, Any]) -> list[HourPoint]:
    h = data.get("hourly") or {}
    times = h.get("time") or []
    if not times:
        return []

    def col(name: str) -> list[Any]:
        c = h.get(name) or []
        return c if len(c) == len(times) else [None] * len(times)

    def shifted(name: str) -> list[float | None]:
        """Werte 'der vorangegangenen Stunde' auf den Stundenbeginn legen."""
        c = [_f(x) for x in col(name)]
        return c[1:] + [None]

    t2, rh, pm = col("temperature_2m"), col("relative_humidity_2m"), col("pressure_msl")
    ws, wd, cc = col("wind_speed_10m"), col("wind_direction_10m"), col("cloud_cover")
    wc = col("weather_code")
    pp = col("precipitation_probability")
    precip, gust, rad = shifted("precipitation"), shifted("wind_gusts_10m"), shifted("shortwave_radiation")
    uvi = shifted("uv_index")  # Mittel der vorangegangenen Stunde -> auf Stundenbeginn legen
    vis = [_f(x) for x in col("visibility")]  # Meter, Momentanwert
    out: list[HourPoint] = []
    for i, ts in enumerate(times):
        try:
            t = _parse_time(ts)
        except (TypeError, ValueError):
            continue
        code = _f(wc[i])
        out.append(
            HourPoint(
                time=t,
                temperature=_f(t2[i]), humidity=_f(rh[i]), pressure=_f(pm[i]),
                wind_speed=_f(ws[i]), wind_gust=gust[i], wind_bearing=_f(wd[i]),
                cloud_cover=_f(cc[i]), precipitation=precip[i], precip_prob=_f(pp[i]),
                radiation=rad[i],
                condition=WMO_TO_HA.get(int(code)) if code is not None else None,
                uv_index=uvi[i],
                visibility=None if vis[i] is None else vis[i] / 1000.0,
            )
        )
    return out


# ------------------------------------------------------------------- Met.no
def parse_metno(data: dict[str, Any]) -> list[HourPoint]:
    """MET Norway locationforecast 2.0 (complete; compact funktioniert ebenfalls, liefert aber keinen UV).

    Bis ca. 60 h liegen stündliche Werte mit `next_1_hours` vor, danach
    6-Stunden-Schritte (`next_6_hours`). Letztere werden auf Stunden
    verteilt: Momentanwerte linear, Niederschlag gleichmässig.
    """
    ts = (data.get("properties") or {}).get("timeseries") or []
    rows: list[dict[str, Any]] = []
    for e in ts:
        try:
            t = _parse_time(e["time"])
        except (KeyError, TypeError, ValueError):
            continue
        d = e.get("data") or {}
        det = (d.get("instant") or {}).get("details") or {}
        n1, n6 = d.get("next_1_hours"), d.get("next_6_hours")
        period, nxt = (1, n1) if n1 else ((6, n6) if n6 else (1, None))
        nd = (nxt or {}).get("details") or {}
        rows.append(
            {
                "t": t, "period": period,
                "temp": _f(det.get("air_temperature")),
                "rh": _f(det.get("relative_humidity")),
                "p": _f(det.get("air_pressure_at_sea_level")),
                "ws": _f(det.get("wind_speed")),
                "wd": _f(det.get("wind_from_direction")),
                "cc": _f(det.get("cloud_area_fraction")),
                "gust": _f(det.get("wind_speed_of_gust")),
                "uvc": _f(det.get("ultraviolet_index_clear_sky")),
                "fog": _f(det.get("fog_area_fraction")),
                "precip": _f(nd.get("precipitation_amount")),
                "pprob": _f(nd.get("probability_of_precipitation")),
                "cond": symbol_to_ha(((nxt or {}).get("summary") or {}).get("symbol_code")),
            }
        )
    rows.sort(key=lambda r: r["t"])
    out: list[HourPoint] = []
    for i, r in enumerate(rows):
        nxt_row = rows[i + 1] if i + 1 < len(rows) else None
        gap_h = r["period"] if nxt_row is None else max(
            1, int(round((nxt_row["t"] - r["t"]).total_seconds() / 3600))
        )
        for k in range(gap_h):
            f = k / gap_h
            def lin(key: str) -> float | None:
                a = r[key]
                b = nxt_row[key] if nxt_row else None
                if a is None:
                    return None
                return a if b is None or k == 0 else a + (b - a) * f
            wd = r["wd"]
            if wd is not None and nxt_row and nxt_row["wd"] is not None and k:
                wd = circ_interp(wd, nxt_row["wd"], f)
            covered = k < r["period"]
            pr = r["precip"]
            # UV nur an Stunden mit stündlichem Wert: Wolkenfaktor auf den Klarhimmel-Wert.
            # Bei 6-h-Schritten wäre eine lineare Mischung über die Nacht falsch -> kein Wert.
            uv = None
            if k == 0 and r["period"] == 1 and r["uvc"] is not None:
                uv = r["uvc"] * cloud_factor(r["cc"])
            out.append(
                HourPoint(
                    time=r["t"] + timedelta(hours=k),
                    temperature=lin("temp"), humidity=lin("rh"), pressure=lin("p"),
                    wind_speed=None if lin("ws") is None else lin("ws") * MS_TO_KMH,
                    wind_gust=None if r["gust"] is None else r["gust"] * MS_TO_KMH,
                    wind_bearing=wd, cloud_cover=lin("cc"),
                    precipitation=(pr / r["period"]) if (pr is not None and covered) else None,
                    precip_prob=r["pprob"] if covered else None,
                    condition=r["cond"] if covered else None,
                    uv_index=uv,
                )
            )
    return out


# ---------------------------------------------------------------- Bright Sky
def parse_brightsky(data: dict[str, Any]) -> list[HourPoint]:
    """Bright Sky /weather (DWD MOSMIX + Beobachtungen).

    Standardeinheiten (units=dwd): Wind km/h, Druck hPa, Niederschlag mm.
    Niederschlag bezieht sich auf die vorangegangene Stunde und wird auf den
    Stundenbeginn verschoben.
    """
    rows = data.get("weather") or []
    parsed: list[tuple[datetime, dict[str, Any]]] = []
    for r in rows:
        try:
            parsed.append((_parse_time(r["timestamp"]), r))
        except (KeyError, TypeError, ValueError):
            continue
    parsed.sort(key=lambda x: x[0])
    out: list[HourPoint] = []
    for i, (t, r) in enumerate(parsed):
        nxt = parsed[i + 1] if i + 1 < len(parsed) and (parsed[i + 1][0] - t) == timedelta(hours=1) else None
        nr = nxt[1] if nxt else {}
        out.append(
            HourPoint(
                time=t,
                temperature=_f(r.get("temperature")),
                humidity=_f(r.get("relative_humidity")),
                pressure=_f(r.get("pressure_msl")),
                wind_speed=_f(r.get("wind_speed")),
                wind_gust=_f(nr.get("wind_gust_speed")) if nxt else _f(r.get("wind_gust_speed")),
                wind_bearing=_f(r.get("wind_direction")),
                cloud_cover=_f(r.get("cloud_cover")),
                precipitation=_f(nr.get("precipitation")) if nxt else None,
                precip_prob=_f(r.get("precipitation_probability")),
                condition=BRIGHTSKY_ICON_TO_HA.get(str(r.get("icon") or "")),
                visibility=None if _f(r.get("visibility")) is None else _f(r.get("visibility")) / 1000.0,
            )
        )
    return out


# ------------------------------------------------- vorhandene HA-Wetterentität
def parse_ha_forecast(
    forecast: list[dict[str, Any]],
    units: dict[str, str | None],
) -> list[HourPoint]:
    """Ergebnis von `weather.get_forecasts` (type=hourly) umrechnen.

    `units` stammt aus den Attributen der Entität (temperature_unit,
    wind_speed_unit, pressure_unit, precipitation_unit).
    """
    out: list[HourPoint] = []
    for e in forecast or []:
        try:
            t = _parse_time(str(e["datetime"]))
        except (KeyError, TypeError, ValueError):
            continue

        def g(key: str, conv=None, unit: str | None = None) -> float | None:
            v = _f(e.get(key))
            if v is None:
                return None
            return conv(v, unit) if conv else v

        out.append(
            HourPoint(
                time=t.replace(minute=0, second=0, microsecond=0),
                temperature=g("temperature", temp_to_c, units.get("temperature")),
                humidity=g("humidity"),
                pressure=g("pressure", pressure_to_hpa, units.get("pressure")),
                wind_speed=g("wind_speed", wind_to_kmh, units.get("wind_speed")),
                wind_gust=g("wind_gust_speed", wind_to_kmh, units.get("wind_speed")),
                wind_bearing=g("wind_bearing") if isinstance(e.get("wind_bearing"), (int, float)) else None,
                cloud_cover=g("cloud_coverage"),
                precipitation=g("precipitation", precip_to_mm, units.get("precipitation")),
                precip_prob=g("precipitation_probability"),
                condition=e.get("condition") if isinstance(e.get("condition"), str) else None,
                uv_index=g("uv_index"),
            )
        )
    return out
