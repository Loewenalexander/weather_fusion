"""Fusionskern: Anbieter zusammenführen, an der Station kalibrieren, Fallbacks.

Reines Python (keine HA-Imports) – vollständig mit pytest testbar.

Ablauf je Lauf (`run_fusion`):
 1. Anbieterdaten bereinigen, Gewichte aus gelerntem Fehler (MAE) bestimmen
 2. Stündlich fusionieren (Ausreisser raus, gewichtetes Mittel)
 3. Station prüfen (Grenzen, Alter, Sprung, Abweichung zum Anbieter-Mittel)
 4. Versatz Station–Anbieter lernen und mit Abklingzeit auf die Prognose legen
 5. Niederschlag: Nowcast aus Regensensor + Verhältnis der 24-h-Summen
 6. Zustände ableiten, Tageswerte bilden, Qualitätsstufe bestimmen
"""
from __future__ import annotations

import math
import statistics
from dataclasses import replace
from datetime import datetime, timedelta, tzinfo
from typing import Any

from .models import (
    BIAS_VARS,
    FusedHour,
    FusionParams,
    FusionResult,
    FusionState,
    HourPoint,
    ProviderForecast,
    StationReading,
)
from .plausibility import (
    OUTLIER_TOL,
    check_station,
    clean_point,
    filter_outliers,
    in_range,
    resolve_pressure_mode,
)
from .units import (
    apparent_temperature,
    circ_interp,
    circ_mean,
    clear_sky_ghi,
    clear_sky_uvi,
    cloud_factor,
    dew_point,
    floor_hour,
    is_day,
    moon_phase,
    sun_elevation,
    sun_times,
    to_utc,
)

HOUR = timedelta(hours=1)
SCALE = {"temperature": 1.5, "humidity": 8.0, "pressure": 1.5, "wind_speed": 6.0}
BIAS_CAP = {"temperature": 6.0, "humidity": 25.0, "pressure": 15.0, "wind_speed": 15.0}
MIN_SAMPLES = 12  # ab dieser Anzahl Vergleiche wird ein Anbieter bewertet
PRECIP_CONDS = {"rainy", "pouring", "snowy", "snowy-rainy", "hail", "lightning", "lightning-rainy"}
RAIN_CONDS = {"rainy", "pouring", "lightning-rainy"}
INSTANT = ("temperature", "humidity", "pressure", "wind_speed", "wind_bearing", "cloud_cover")


# --------------------------------------------------------------------------
# Hilfen
# --------------------------------------------------------------------------
def _age_h(state: FusionState, key: str, now: datetime) -> float | None:
    ts = state.updated.get(key)
    if not ts:
        return None
    try:
        return max(0.0, (now - to_utc(datetime.fromisoformat(ts))).total_seconds() / 3600.0)
    except ValueError:
        return None


def provider_value_at(prov: ProviderForecast, var: str, t: datetime, by_time: dict | None = None) -> float | None:
    """Anbieterwert zur Zeit t (linear zwischen Stunden, kein Extrapolieren)."""
    bt = by_time if by_time is not None else prov.by_time()
    t0 = floor_hour(t)
    a = bt.get(t0)
    av = getattr(a, var, None) if a else None
    if t == t0:
        return av
    b = bt.get(t0 + HOUR)
    bv = getattr(b, var, None) if b else None
    f = (t - t0).total_seconds() / 3600.0
    if av is not None and bv is not None:
        return circ_interp(av, bv, f) if var == "wind_bearing" else av + (bv - av) * f
    return av if av is not None and f < 0.5 else (bv if bv is not None and f >= 0.5 else av)


def _wmean(items: list[tuple[float, float]]) -> float | None:
    tw = sum(w for _, w in items)
    return None if tw <= 0 else sum(v * w for v, w in items) / tw


# --------------------------------------------------------------------------
# Gewichte
# --------------------------------------------------------------------------
def compute_weights(
    provs: list[ProviderForecast], state: FusionState, params: FusionParams, now: datetime
) -> dict[str, dict[str, float]]:
    """weights[gruppe][anbieter]; Gruppen: temperature, humidity, pressure, wind_speed, overall."""
    names = [p.name for p in provs]
    out: dict[str, dict[str, float]] = {}
    for var in (*BIAS_VARS,):
        raw: dict[str, float] = {}
        known: list[float] = []
        for n in names:
            mae = state.mae.get(n, {}).get(var)
            cnt = state.mae_n.get(n, {}).get(var, 0)
            if mae is not None and cnt >= MIN_SAMPLES:
                w = 1.0 / (mae / SCALE[var] + 0.25)
                raw[n] = w
                known.append(w)
        neutral = (sum(known) / len(known)) if known else 1.0
        w_all = {n: raw.get(n, neutral) for n in names}
        if params.weighting == "equal":
            w_all = {n: 1.0 for n in names}
        elif params.weighting == "best" and known:
            best = max(w_all, key=lambda n: w_all[n])
            w_all = {n: (1.0 if n == best else 0.001) for n in names}
        out[var] = w_all
    for p in provs:  # Alterungsabschlag
        age = (now - p.fetched_at).total_seconds() / 3600.0
        if age > 3.0:
            for var in BIAS_VARS:
                out[var][p.name] *= 0.5
    out["overall"] = {
        n: sum(out[v][n] for v in BIAS_VARS) / len(BIAS_VARS) for n in names
    }
    return out


def _wgroup(var: str) -> str:
    if var in ("wind_gust", "wind_bearing"):
        return "wind_speed"
    return var if var in BIAS_VARS else "overall"


def best_provider(weights: dict[str, dict[str, float]]) -> str | None:
    ov = weights.get("overall") or {}
    return max(ov, key=lambda n: ov[n]) if ov else None


# --------------------------------------------------------------------------
# Stündliche Fusion
# --------------------------------------------------------------------------
def vote_condition(items: list[tuple[str, float]]) -> str | None:
    items = [(c, w) for c, w in items if c]
    if not items:
        return None
    total = sum(w for _, w in items)
    if total <= 0:
        return items[0][0]
    wet = [(c, w) for c, w in items if c in PRECIP_CONDS]
    if sum(w for _, w in wet) >= 0.5 * total:
        tally: dict[str, float] = {}
        for c, w in wet:
            tally[c] = tally.get(c, 0.0) + w
        if sum(w for c, w in wet if c.startswith("lightning")) >= 0.3 * total:
            return "lightning-rainy"
        return max(tally, key=lambda c: tally[c])
    tally = {}
    for c, w in items:
        if c not in PRECIP_CONDS:
            tally[c] = tally.get(c, 0.0) + w
    return max(tally, key=lambda c: tally[c]) if tally else None


def estimate_ghi(lat: float, lon: float, t_mid: datetime, cloud_pct: float | None) -> float | None:
    """Globalstrahlung aus Sonnenstand und Bewölkung (Kasten-Czeplak)."""
    if cloud_pct is None:
        return None
    cs = clear_sky_ghi(sun_elevation(lat, lon, t_mid))
    return max(0.0, cs * (1.0 - 0.75 * (cloud_pct / 100.0) ** 3.4))


def fuse_hourly(
    provs: list[ProviderForecast],
    weights: dict[str, dict[str, float]],
    params: FusionParams,
    now: datetime,
    tz: tzinfo,
    station_ref: dict[str, float] | None = None,
) -> list[FusedHour]:
    if not provs:
        return []
    bts = {p.name: p.by_time() for p in provs}
    start = floor_hour(now) - 24 * HOUR
    end = floor_hour(now) + HOUR * params.horizon_h
    t, grid = start, []
    while t <= end:
        grid.append(t)
        t += HOUR
    out: list[FusedHour] = []
    ref = station_ref or {}
    for g in grid:
        fh = FusedHour(time=g)
        any_data = False
        used: set[str] = set()
        for var in (*INSTANT, "wind_gust"):
            vals = {
                p.name: v
                for p in provs
                if (v := provider_value_at(p, var, g, bts[p.name])) is not None
            }
            if not vals:
                continue
            if var in OUTLIER_TOL:
                vals, _ = filter_outliers(vals, OUTLIER_TOL[var], ref.get(var))
            grp = weights.get(_wgroup(var), {})
            ws = [grp.get(n, 1.0) for n in vals]
            if var == "wind_bearing":
                setattr(fh, var, circ_mean(list(vals.values()), ws))
            else:
                setattr(fh, var, _wmean(list(zip(vals.values(), ws))))
            used.update(vals)
            any_data = True
            if var == "temperature" and len(vals) >= 2:
                fh.spread_temperature = statistics.pstdev(vals.values())
        ov = weights.get("overall", {})
        for var in ("precipitation", "precip_prob", "radiation", "uv_index", "visibility"):
            items = [
                (getattr(bts[p.name][g], var), ov.get(p.name, 1.0))
                for p in provs
                if g in bts[p.name] and getattr(bts[p.name][g], var) is not None
            ]
            v = _wmean(items)
            if v is not None:
                setattr(fh, var, v)
                any_data = True
                used.update(p.name for p in provs if g in bts[p.name] and getattr(bts[p.name][g], var) is not None)
        cond_items = [
            (bts[p.name][g].condition, ov.get(p.name, 1.0)) for p in provs if g in bts[p.name]
        ]
        fh.condition = vote_condition([(c, w) for c, w in cond_items if c])
        if fh.condition:
            any_data = True
        if not any_data:
            continue
        fh.n_sources = len(used)
        if fh.radiation is None:
            fh.radiation = estimate_ghi(params.latitude, params.longitude, g + HOUR / 2, fh.cloud_cover)
        if fh.uv_index is None and fh.cloud_cover is not None:
            # Kein Anbieter liefert UV: aus Sonnenstand und Bewölkung schätzen (gekennzeichnet)
            elev = sun_elevation(params.latitude, params.longitude, g + HOUR / 2)
            fh.uv_index = clear_sky_uvi(elev) * cloud_factor(fh.cloud_cover)
            fh.uv_estimated = True
        out.append(fh)
    return out


def _interp_hours(hours: list[FusedHour], var: str, t: datetime) -> float | None:
    bt = {h.time: h for h in hours}
    t0 = floor_hour(t)
    a, b = bt.get(t0), bt.get(t0 + HOUR)
    av = getattr(a, var, None) if a else None
    bv = getattr(b, var, None) if b else None
    f = (t - t0).total_seconds() / 3600.0
    if av is not None and bv is not None:
        return circ_interp(av, bv, f) if var == "wind_bearing" else av + (bv - av) * f
    return av if av is not None else bv


# --------------------------------------------------------------------------
# Lernen: Versatz, Anbieter-Fehler, Regenverhältnis
# --------------------------------------------------------------------------
def _ewma(old: float | None, new: float, age_h: float | None, halflife_h: float) -> float:
    if old is None or age_h is None:
        return new
    a = 1.0 - 0.5 ** (age_h / halflife_h)
    return old + a * (new - old)


def update_bias(state: FusionState, deltas: dict[str, float], now: datetime, params: FusionParams) -> None:
    for var, d in deltas.items():
        key = f"bias:{var}"
        old = state.bias.get(var)
        age = _age_h(state, key, now)
        if old is None or age is None:
            # Kaltstart: dauerhafter Versatz beginnt bei 0 und lernt langsam aus vielen
            # Messungen; ein einzelner Momentwert darf ihn nicht festschreiben.
            old, age = 0.0, 0.25
        new = _ewma(old, d, age, params.persistent_halflife_h)
        cap = BIAS_CAP[var]
        state.bias[var] = max(-cap, min(cap, new))
        state.updated[key] = now.isoformat()


def persistent_bias(state: FusionState, var: str, now: datetime, params: FusionParams) -> float:
    b = state.bias.get(var)
    if b is None:
        return 0.0
    age = _age_h(state, f"bias:{var}", now) or 0.0
    return b * 0.5 ** (age / params.persistent_halflife_h)  # alter Versatz klingt ab


def update_provider_mae(
    state: FusionState,
    provs: list[ProviderForecast],
    station_ok: dict[str, float],
    now: datetime,
    params: FusionParams,
) -> None:
    for p in provs:
        bt = p.by_time()
        for var in BIAS_VARS:
            sv = station_ok.get(var)
            pv = provider_value_at(p, var, now, bt)
            if sv is None or pv is None:
                continue
            err = abs(pv - sv)
            key = f"mae:{p.name}:{var}"
            mae = state.mae.setdefault(p.name, {})
            cnt = state.mae_n.setdefault(p.name, {})
            mae[var] = _ewma(mae.get(var), err, _age_h(state, key, now), params.mae_halflife_h)
            cnt[var] = cnt.get(var, 0) + 1
            state.updated[key] = now.isoformat()


def update_rain_ratio(
    state: FusionState,
    hours: list[FusedHour],
    station_24h: float | None,
    now: datetime,
    params: FusionParams,
) -> None:
    """Verhältnis Station/Modell der 24-h-Regensumme (Modell: vergangene Stunden)."""
    key = "rain_ratio"
    age = _age_h(state, key, now)
    cur = floor_hour(now)
    past = [h for h in hours if cur - 24 * HOUR <= h.time < cur and h.precipitation is not None]
    target = None
    if station_24h is not None and len(past) >= 18:
        model = sum(h.precipitation for h in past) * (24.0 / len(past))
        if model >= 2.0:
            target = max(0.5, min(2.0, station_24h / model)) if station_24h > 0 else 0.5
    if target is None:
        target = 1.0  # keine Aussage: langsam zu 1 zurück
        state.rain_ratio = _ewma(state.rain_ratio, target, age, 24.0)
    else:
        state.rain_ratio = _ewma(state.rain_ratio, target, age, 12.0)
    state.updated[key] = now.isoformat()


# --------------------------------------------------------------------------
# Korrektur
# --------------------------------------------------------------------------
def correct_hours(
    hours: list[FusedHour],
    deltas: dict[str, float],
    state: FusionState,
    params: FusionParams,
    now: datetime,
    rain_rate: float | None,
    radiation_ratio: float | None,
    uv_ratio: float | None = None,
    wet_now: bool = False,
) -> None:
    tau = {
        "temperature": params.tau_temperature_h,
        "humidity": params.tau_humidity_h,
        "pressure": params.tau_pressure_h,
        "wind_speed": params.tau_wind_h,
    }
    P = {v: persistent_bias(state, v, now, params) for v in BIAS_VARS}
    ratio = max(0.5, min(2.0, state.rain_ratio))
    for h in hours:
        lead = (h.time - now).total_seconds() / 3600.0
        ended = h.time + HOUR <= now  # Stunde ist vorbei: nur der dauerhafte Versatz
        lead_eff = max(0.0, lead)  # laufende Stunde zählt als "jetzt"
        for var in BIAS_VARS:
            p = P[var]
            d = deltas.get(var, p)
            off = p if ended else p + (d - p) * math.exp(-lead_eff / tau[var])
            val = getattr(h, var)
            if val is None:
                continue
            new = val + off
            if var == "humidity":
                new = max(0.0, min(100.0, new))
            elif var == "wind_speed":
                new = max(0.0, new)
            setattr(h, var, new)
            if var == "wind_speed" and h.wind_gust is not None:
                h.wind_gust = max(new, h.wind_gust + off)
            h.corrected = h.corrected or abs(off) > 1e-9

        # Niederschlag
        if h.precipitation is not None:
            lead_p = lead_eff
            if params.rain_correction:
                h.precipitation *= 1.0 + (ratio - 1.0) * math.exp(-lead_p / 24.0)
                if rain_rate is not None and h.time + HOUR > now:
                    if rain_rate >= 0.1:
                        w = math.exp(-lead_p / 1.5)
                        h.precipitation = w * rain_rate + (1 - w) * h.precipitation
                        if h.precip_prob is not None:
                            h.precip_prob = max(h.precip_prob, 100.0 * w)
                        else:
                            h.precip_prob = 100.0 * w
                    else:
                        h.precipitation *= 0.3 + 0.7 * (1.0 - math.exp(-lead_p / 1.5))
                if wet_now and (rain_rate is None or rain_rate < 0.1) and h.time + HOUR > now:
                    # „Regen erkannt“ ohne Menge: nur die Wahrscheinlichkeit der aktuellen Stunde anheben
                    w = math.exp(-lead_p / 1.5)
                    h.precip_prob = max(h.precip_prob or 0.0, 100.0 * w)
            h.precipitation = max(0.0, h.precipitation)

        # Strahlung (PV)
        if h.radiation is not None and radiation_ratio is not None and not ended:
            r = 1.0 + (radiation_ratio - 1.0) * math.exp(-lead_eff / 3.0)
            h.radiation = max(0.0, h.radiation * r)
        if h.uv_index is not None and uv_ratio is not None and not ended:
            r = 1.0 + (uv_ratio - 1.0) * math.exp(-lead_eff / 3.0)
            h.uv_index = max(0.0, h.uv_index * r)

        # Zustand an korrigierten Niederschlag angleichen
        if h.precipitation is not None:
            temp = h.temperature if h.temperature is not None else 5.0
            wet = h.precipitation >= 0.2
            if wet and (h.condition not in PRECIP_CONDS):
                h.condition = "snowy" if temp <= 0.5 else ("snowy-rainy" if temp <= 2.0 else "rainy")
            elif wet and h.condition == "rainy" and h.precipitation >= 7.0:
                h.condition = "pouring"
            elif h.precipitation < 0.05 and h.condition in RAIN_CONDS | {"snowy", "snowy-rainy"} and not (
                h.precip_prob is not None and h.precip_prob >= 60
            ):
                h.condition = "cloudy" if (h.cloud_cover or 100.0) >= 60 else "partlycloudy"


def derive_hours(hours: list[FusedHour]) -> None:
    """Taupunkt und gefühlte Temperatur aus den (korrigierten) Werten ableiten."""
    for h in hours:
        if h.temperature is not None and h.humidity is not None:
            h.dew_point = dew_point(h.temperature, h.humidity)
            h.apparent_temperature = apparent_temperature(h.temperature, h.humidity, h.wind_speed or 0.0)


# --------------------------------------------------------------------------
# Aktuelle Werte, Tageswerte
# --------------------------------------------------------------------------
def condition_for_time(cond: str | None, lat: float, lon: float, t_mid: datetime) -> str | None:
    if cond == "sunny" and not is_day(lat, lon, t_mid):
        return "clear-night"
    if cond == "clear-night" and is_day(lat, lon, t_mid):
        return "sunny"
    return cond


def current_condition(
    station_ok: dict[str, float],
    fh: FusedHour | None,
    params: FusionParams,
    now: datetime,
) -> tuple[str | None, str]:
    rr = station_ok.get("rain_rate")
    if rr is not None and rr >= 0.1:
        t = station_ok.get("temperature")
        if t is not None and t <= 0.5:
            return "snowy", "station"
        return ("pouring" if rr >= 4.0 else "rainy"), "station"
    if station_ok.get("rain_detected", 0.0) >= 0.5:
        # „Regen erkannt“-Schalter ohne Menge: leichter Regen bzw. Schnee
        t = station_ok.get("temperature")
        return ("snowy" if (t is not None and t <= 0.5) else "rainy"), "station"
    elev = sun_elevation(params.latitude, params.longitude, now)
    rad = station_ok.get("radiation")
    if rad is not None and elev >= 10.0:
        kt = rad / max(clear_sky_ghi(elev), 1.0)
        c = "sunny" if kt >= 0.75 else ("partlycloudy" if kt >= 0.35 else "cloudy")
        if not (fh and fh.condition in PRECIP_CONDS | {"fog"} and rr is None):
            return c, "station"
    c = fh.condition if fh else None
    if c in RAIN_CONDS | {"snowy", "snowy-rainy"} and rr is not None and rr < 0.1:
        c = "cloudy" if (fh and (fh.cloud_cover or 100) >= 60) else "partlycloudy"
    return condition_for_time(c, params.latitude, params.longitude, now), "forecast"


def aggregate_daily(
    hours: list[FusedHour], tz: tzinfo, params: FusionParams, now: datetime
) -> list[dict[str, Any]]:
    days: dict[Any, list[FusedHour]] = {}
    today = now.astimezone(tz).date()
    for h in hours:
        d = h.time.astimezone(tz).date()
        if d >= today:
            days.setdefault(d, []).append(h)
    out: list[dict[str, Any]] = []
    for d in sorted(days):
        hs = days[d]
        temps = [h.temperature for h in hs if h.temperature is not None]
        precs = [h.precipitation for h in hs if h.precipitation is not None]
        probs = [h.precip_prob for h in hs if h.precip_prob is not None]
        gusts = [h.wind_gust for h in hs if h.wind_gust is not None]
        winds = [h.wind_speed for h in hs if h.wind_speed is not None]
        day_hs = [h for h in hs if 6 <= h.time.astimezone(tz).hour <= 21] or hs
        conds = [h.condition for h in day_hs if h.condition]
        clouds = [h.cloud_cover for h in day_hs if h.cloud_cover is not None]
        psum = sum(precs) if precs else None
        wet_hours = sum(1 for h in day_hs if (h.precipitation or 0) >= 0.2)
        if any(c.startswith("lightning") for c in conds):
            cond = "lightning-rainy"
        elif (psum is not None and psum >= 1.0) or wet_hours >= 3:
            wet_c = [c for c in conds if c in PRECIP_CONDS]
            cond = max(set(wet_c), key=wet_c.count) if wet_c else "rainy"
            if cond == "rainy" and psum is not None and psum >= 15.0:
                cond = "pouring"
        elif conds and conds.count("fog") > len(conds) / 2:
            cond = "fog"
        elif clouds:
            m = sum(clouds) / len(clouds)
            cond = "sunny" if m < 25 else ("partlycloudy" if m < 65 else "cloudy")
        else:
            cond = max(set(conds), key=conds.count) if conds else None
        mid = datetime.combine(d, datetime.min.time(), tzinfo=tz)
        rad_sum = [h.radiation for h in hs if h.radiation is not None]
        uvs = [h.uv_index for h in hs if h.uv_index is not None]
        feels = [h.apparent_temperature for h in hs if h.apparent_temperature is not None]
        dews = [h.dew_point for h in hs if h.dew_point is not None]
        out.append(
            {
                "datetime": to_utc(mid).isoformat(),
                "local_date": d.isoformat(),
                "temperature": max(temps) if temps else None,
                "templow": min(temps) if temps else None,
                "precipitation": psum,
                "precip_prob": max(probs) if probs else None,
                "wind_speed": max(winds) if winds else None,
                "wind_gust": max(gusts) if gusts else None,
                "wind_bearing": circ_mean([h.wind_bearing for h in hs if h.wind_bearing is not None]),
                "humidity": (sum(h.humidity for h in hs if h.humidity is not None) / max(1, sum(1 for h in hs if h.humidity is not None))) if any(h.humidity is not None for h in hs) else None,
                "pressure": (sum(h.pressure for h in hs if h.pressure is not None) / max(1, sum(1 for h in hs if h.pressure is not None))) if any(h.pressure is not None for h in hs) else None,
                "cloud_cover": (sum(clouds) / len(clouds)) if clouds else None,
                "condition": "sunny" if cond == "clear-night" else cond,
                "ghi_kwh_m2": (sum(rad_sum) / 1000.0) if rad_sum else None,
                "uv_index": max(uvs) if uvs else None,
                "apparent_temperature": max(feels) if feels else None,
                "dew_point": (sum(dews) / len(dews)) if dews else None,
            }
        )
    return out


# --------------------------------------------------------------------------
# Hauptfunktion
# --------------------------------------------------------------------------
CORE_STATION_VARS = ("temperature", "humidity", "pressure", "wind_speed")


def run_fusion(
    provs_in: list[ProviderForecast],
    reading: StationReading | None,
    state: FusionState,
    params: FusionParams,
    now: datetime,
    tz: tzinfo,
    prev_ok: dict[str, tuple[float, datetime]] | None = None,
    station_configured: set[str] | None = None,
    expected_providers: int | None = None,
) -> tuple[FusionResult, dict[str, tuple[float, datetime]]]:
    now = to_utc(now)
    prev_ok = dict(prev_ok or {})
    configured = set(station_configured or set())

    # 1. Anbieter: veraltete verwerfen, Werte bereinigen
    provs: list[ProviderForecast] = []
    for p in provs_in:
        age_h = (now - to_utc(p.fetched_at)).total_seconds() / 3600.0
        if age_h > params.max_provider_age_h or not p.points:
            continue
        provs.append(
            ProviderForecast(p.name, to_utc(p.fetched_at), [clean_point(pt) for pt in p.points])
        )

    weights = compute_weights(provs, state, params, now)
    hours = fuse_hourly(provs, weights, params, now, tz)
    ens_now = {v: _interp_hours(hours, v, now) for v in (*BIAS_VARS, "cloud_cover")}

    # 2. Druckmodus bestimmen, Station prüfen
    raw = reading.values if reading else {}
    mode = resolve_pressure_mode(
        raw.get("pressure"), raw.get("temperature"), ens_now.get("pressure"), params, state.pressure_mode
    )
    if mode and state.pressure_mode != mode and params.pressure_mode == "auto":
        state.pressure_mode = mode
    chk = check_station(reading, params, configured, ens_now, prev_ok, now, mode or state.pressure_mode)
    st = chk.values
    for var in ("temperature", "humidity", "pressure"):
        if var in st:
            prev_ok[var] = (st[var], now)

    # 3. Lernen (nur mit plausibler Station UND vorhandenen Anbietern)
    deltas: dict[str, float] = {}
    if provs:
        for var in BIAS_VARS:
            if var in st and ens_now.get(var) is not None:
                deltas[var] = st[var] - ens_now[var]
        update_bias(state, deltas, now, params)
        update_provider_mae(state, provs, st, now, params)
    update_rain_ratio(state, hours, st.get("rain_24h"), now, params)

    # 4. Korrektur der Prognose
    rad_ratio = None
    elev = sun_elevation(params.latitude, params.longitude, now)
    cur_slot = next((h for h in hours if h.time == floor_hour(now)), None)
    if "radiation" in st and cur_slot and cur_slot.radiation and elev >= 8.0 and cur_slot.radiation >= 80.0:
        rad_ratio = max(0.2, min(2.0, st["radiation"] / cur_slot.radiation))
    uv_ratio = None
    if "uv_index" in st and cur_slot and cur_slot.uv_index and elev >= 8.0 and cur_slot.uv_index >= 0.5:
        uv_ratio = max(0.2, min(2.0, st["uv_index"] / cur_slot.uv_index))
    elif rad_ratio is not None:
        uv_ratio = rad_ratio  # UV folgt grob der Globalstrahlung (Bewölkung)
    online_hours = [replace(h) for h in hours]  # reine Online-Prognose, ohne Stationsabgleich
    correct_hours(hours, deltas, state, params, now, st.get("rain_rate"), rad_ratio, uv_ratio,
                  wet_now=st.get("rain_detected", 0.0) >= 0.5)
    derive_hours(hours)
    derive_hours(online_hours)

    # 5. Aktuelle Werte: Station wenn plausibel, sonst Prognose
    current: dict[str, Any] = {}
    source: dict[str, str] = {}
    for var in (*BIAS_VARS, "wind_gust", "wind_bearing", "cloud_cover"):
        if var in st:
            current[var], source[var] = st[var], "station"
        else:
            v = _interp_hours(hours, var, now)
            if v is not None:
                current[var], source[var] = v, "forecast"
    if "temperature" in current and "humidity" in current:
        current["dew_point"] = dew_point(current["temperature"], current["humidity"])
        current["apparent_temperature"] = apparent_temperature(
            current["temperature"], current["humidity"], current.get("wind_speed", 0.0)
        )
    if "dew_point" in current:
        both_station = source.get("temperature") == "station" and source.get("humidity") == "station"
        source["dew_point"] = source["apparent_temperature"] = "station" if both_station else "forecast"
    if "uv_index" in st:
        current["uv_index"], source["uv_index"] = st["uv_index"], "station"
    else:
        uvv = _interp_hours(hours, "uv_index", now)
        if uvv is not None:
            current["uv_index"] = uvv
            source["uv_index"] = "estimate" if (cur_slot and cur_slot.uv_estimated) else "forecast"
    vis = _interp_hours(hours, "visibility", now)
    if vis is not None:
        current["visibility"], source["visibility"] = vis, "forecast"
    if "rain_24h" in st:
        current["rain_24h"], source["rain_24h"] = st["rain_24h"], "station"
    cond, csrc = current_condition(st, cur_slot, params, now)
    if cond:
        current["condition"], source["condition"] = cond, csrc
    if "rain_rate" in st:
        current["rain_rate"] = st["rain_rate"]
    if "radiation" in st:
        current["radiation"], source["radiation"] = st["radiation"], "station"
    elif cur_slot and cur_slot.radiation is not None:
        current["radiation"], source["radiation"] = cur_slot.radiation, "forecast"

    # Tag/Nacht auf stündlichen Zuständen
    for h in (*hours, *online_hours):
        h.condition = condition_for_time(h.condition, params.latitude, params.longitude, h.time + HOUR / 2)

    # Ausgabe: ab aktueller Stunde
    out_hours = [h for h in hours if h.time >= floor_hour(now)]
    daily = aggregate_daily(hours, tz, params, now)
    out_online = [h for h in online_hours if h.time >= floor_hour(now)]
    online_daily = aggregate_daily(online_hours, tz, params, now)
    online_current: dict[str, Any] = {}
    for var in (*BIAS_VARS, "wind_gust", "wind_bearing", "cloud_cover", "uv_index", "visibility", "dew_point", "apparent_temperature"):
        v = _interp_hours(online_hours, var, now)
        if v is not None:
            online_current[var] = v
    on_slot = next((h for h in online_hours if h.time == floor_hour(now)), None)
    if on_slot is not None:
        if on_slot.condition:
            online_current["condition"] = condition_for_time(on_slot.condition, params.latitude, params.longitude, now)
        if on_slot.radiation is not None:
            online_current["radiation"] = on_slot.radiation

    # Astronomie (lokaler Tag)
    local_day = now.astimezone(tz).date()
    rise, sset = sun_times(params.latitude, params.longitude, local_day, tz)
    mphase, mname = moon_phase(now)
    astro = {
        "sunrise": rise, "sunset": sset,
        "daylight_h": None if rise is None else (sset - rise).total_seconds() / 3600.0,
        "moon_phase": mphase, "moon_name": mname,
        "sun_elevation": sun_elevation(params.latitude, params.longitude, now),
    }

    # 6. Qualität
    n_ok = sum(1 for v in CORE_STATION_VARS if chk.flags.get(v) == "ok")
    n_conf = sum(1 for v in CORE_STATION_VARS if v in configured) or len(CORE_STATION_VARS)
    exp = expected_providers if expected_providers is not None else len(provs)
    if provs and n_ok:
        quality = "full" if (len(provs) >= exp and n_ok >= min(n_conf, 2)) else "degraded"
    elif provs:
        quality = "providers_only"
    elif n_ok:
        quality = "station_only"
    else:
        quality = "unavailable"

    result = FusionResult(
        hourly=out_hours,
        current=current,
        current_source=source,
        daily=daily,
        station_flags=chk.flags,
        provider_weights={k: dict(v) for k, v in weights.items()},
        best_provider=best_provider(weights),
        used_providers=[p.name for p in provs],
        deltas=deltas,
        quality=quality,
        rain_ratio=state.rain_ratio,
        pressure_mode=mode or state.pressure_mode,
        online_hourly=out_online,
        online_current=online_current,
        online_daily=online_daily,
        station_now=dict(st),
        astro=astro,
    )
    return result, prev_ok
