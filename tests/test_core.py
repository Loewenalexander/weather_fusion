"""Tests für den Fusionskern (ohne Home Assistant)."""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from custom_components.weather_fusion.fusion.engine import (
    compute_weights,
    run_fusion,
    vote_condition,
)
from custom_components.weather_fusion.fusion.models import (
    FusionParams,
    FusionState,
    HourPoint,
    ProviderForecast,
    StationReading,
)
from custom_components.weather_fusion.fusion.plausibility import (
    check_station,
    clean_point,
    filter_outliers,
    resolve_pressure_mode,
)
from custom_components.weather_fusion.fusion.providers import (
    parse_brightsky,
    parse_ha_forecast,
    parse_metno,
    parse_open_meteo,
    symbol_to_ha,
)
from custom_components.weather_fusion.fusion.units import (
    circ_mean,
    dew_point,
    is_day,
    reduce_pressure,
    sun_elevation,
    wind_to_kmh,
)

TZ = ZoneInfo("Europe/Berlin")
NOW = datetime(2026, 11, 27, 12, 20, tzinfo=timezone.utc)
BASE = datetime(2026, 11, 27, 0, 0, tzinfo=timezone.utc)
CORE = {"temperature", "humidity", "pressure", "wind_speed"}
PARAMS = FusionParams(elevation=250.0, latitude=50.83, longitude=9.79)


def prov(name, dt=0.0, dp=0.0, dw=0.0, dh=0.0, cond="cloudy", age_min=30, precip=0.0, hours=200, start=BASE - timedelta(hours=30)):
    pts = [
        HourPoint(
            time=start + timedelta(hours=i),
            temperature=5 + dt, humidity=80 + dh, pressure=993 + dp,
            wind_speed=10 + dw, wind_gust=20 + dw, wind_bearing=200,
            cloud_cover=70, precipitation=precip, condition=cond,
        )
        for i in range(hours)
    ]
    return ProviderForecast(name, NOW - timedelta(minutes=age_min), pts)


def station(**kw):
    vals = {"temperature": 7.0, "humidity": 85.0, "pressure": 964.0, "wind_speed": 14.0,
            "wind_gust": 25.0, "wind_bearing": 210.0}
    vals.update(kw)
    return StationReading(values=vals, ages_s={k: 60.0 for k in vals})


def run(provs, reading, state=None, params=PARAMS, now=NOW, prev=None, expected=None):
    state = state or FusionState()
    return run_fusion(provs, reading, state, params, now, TZ, prev, set(CORE), expected), state


# ----------------------------------------------------------------- Einheiten
def test_units():
    assert wind_to_kmh(10, "m/s") == pytest.approx(36)
    assert wind_to_kmh(10, "mph") == pytest.approx(16.09, abs=0.01)
    assert reduce_pressure(964.0, 7.0, 250.0) == pytest.approx(993.0, abs=2.0)
    assert reduce_pressure(1000.0, 10.0, 0.0) == 1000.0
    assert dew_point(20.0, 50.0) == pytest.approx(9.3, abs=0.2)
    assert circ_mean([350, 10]) == pytest.approx(0, abs=1e-6) or circ_mean([350, 10]) in (pytest.approx(360),)


def test_sun_elevation_bebra():
    noon_summer = datetime(2026, 6, 21, 11, 22, tzinfo=timezone.utc)  # wahrer Mittag in Bebra (12:00 - 39 min Längengrad)
    assert sun_elevation(50.83, 9.79, noon_summer) == pytest.approx(62.6, abs=1.5)
    assert is_day(50.83, 9.79, noon_summer)
    assert not is_day(50.83, 9.79, datetime(2026, 11, 27, 22, 0, tzinfo=timezone.utc))
    assert sun_elevation(50.83, 9.79, datetime(2026, 12, 21, 11, 0, tzinfo=timezone.utc)) == pytest.approx(15.8, abs=1.5)


# ------------------------------------------------------------------- Parser
def test_parse_open_meteo_shifts_interval_values():
    data = {"hourly": {
        "time": ["2026-11-27T10:00", "2026-11-27T11:00", "2026-11-27T12:00"],
        "temperature_2m": [5.0, 6.0, None], "relative_humidity_2m": [80, 70, 60],
        "precipitation": [0.0, 0.4, 1.2], "precipitation_probability": [10, 20, 30],
        "pressure_msl": [1000.0, 1001.0, 1002.0], "wind_speed_10m": [10, 11, 12],
        "wind_direction_10m": [180, 190, 200], "wind_gusts_10m": [20, 22, 24],
        "cloud_cover": [100, 90, 80], "weather_code": [3, 61, 95],
        "shortwave_radiation": [100, 200, 300],
    }}
    pts = parse_open_meteo(data)
    assert [p.time.hour for p in pts] == [10, 11, 12]
    assert pts[0].precipitation == 0.4  # Wert von 11:00 = Summe 10–11
    assert pts[1].precipitation == 1.2
    assert pts[2].precipitation is None  # kein Folgewert
    assert pts[0].radiation == 200 and pts[0].wind_gust == 22
    assert pts[2].temperature is None
    assert [p.condition for p in pts] == ["cloudy", "rainy", "lightning-rainy"]
    assert pts[0].time.tzinfo is not None


def test_parse_open_meteo_robust():
    assert parse_open_meteo({}) == []
    assert parse_open_meteo({"hourly": {"time": []}}) == []
    pts = parse_open_meteo({"hourly": {"time": ["2026-11-27T10:00"], "temperature_2m": [float("nan")]}})
    assert pts[0].temperature is None


def _metno_entry(t, temp, p1=None, p6=None, sym="cloudy"):
    d = {"instant": {"details": {"air_temperature": temp, "air_pressure_at_sea_level": 1000.0,
                                 "relative_humidity": 80.0, "wind_speed": 5.0,
                                 "wind_from_direction": 90.0, "cloud_area_fraction": 50.0}}}
    if p1 is not None:
        d["next_1_hours"] = {"summary": {"symbol_code": sym}, "details": {"precipitation_amount": p1}}
    if p6 is not None:
        d["next_6_hours"] = {"summary": {"symbol_code": sym}, "details": {"precipitation_amount": p6}}
    return {"time": t, "data": d}


def test_parse_metno_hourly_and_six_hourly():
    data = {"properties": {"timeseries": [
        _metno_entry("2026-11-27T10:00:00Z", 4.0, p1=0.5, sym="lightrain"),
        _metno_entry("2026-11-27T11:00:00Z", 5.0, p1=0.0, sym="partlycloudy_day"),
        _metno_entry("2026-11-27T12:00:00Z", 6.0, p6=6.0, sym="heavyrain"),
        _metno_entry("2026-11-27T18:00:00Z", 12.0),
    ]}}
    pts = parse_metno(data)
    assert pts[0].wind_speed == pytest.approx(18.0)  # 5 m/s -> km/h
    assert pts[0].precipitation == 0.5 and pts[0].condition == "rainy"
    six = [p for p in pts if 12 <= p.time.hour < 18]
    assert len(six) == 6
    assert all(p.precipitation == pytest.approx(1.0) for p in six)  # 6 mm / 6 h
    assert six[0].temperature == pytest.approx(6.0) and six[3].temperature == pytest.approx(9.0)
    assert six[0].condition == "pouring"
    assert pts[-1].time.hour == 18 and pts[-1].precipitation is None


def test_symbol_mapping():
    assert symbol_to_ha("clearsky_night") == "sunny"
    assert symbol_to_ha("heavyrainandthunder") == "lightning-rainy"
    assert symbol_to_ha("lightssleetshowers_day") == "snowy-rainy"
    assert symbol_to_ha("snow") == "snowy"
    assert symbol_to_ha(None) is None


def test_parse_brightsky():
    rows = [
        {"timestamp": "2026-11-27T10:00:00+00:00", "temperature": 5.0, "relative_humidity": 80,
         "pressure_msl": 1000.0, "wind_speed": 12.0, "wind_gust_speed": 30.0, "wind_direction": 200,
         "cloud_cover": 90, "precipitation": 0.0, "icon": "cloudy"},
        {"timestamp": "2026-11-27T11:00:00+00:00", "temperature": 6.0, "relative_humidity": 78,
         "pressure_msl": 1001.0, "wind_speed": 14.0, "wind_gust_speed": 35.0, "wind_direction": 210,
         "cloud_cover": 95, "precipitation": 0.8, "icon": "rain"},
    ]
    pts = parse_brightsky({"weather": rows})
    assert pts[0].precipitation == 0.8 and pts[0].wind_gust == 35.0
    assert pts[1].precipitation is None
    assert pts[1].condition == "rainy"
    assert parse_brightsky({}) == []


def test_parse_ha_forecast_converts_units():
    fc = [{"datetime": "2026-11-27T10:00:00+00:00", "temperature": 41.0, "wind_speed": 10.0,
           "pressure": 29.53, "precipitation": 0.1, "wind_bearing": 180, "condition": "rainy"}]
    pt = parse_ha_forecast(fc, {"temperature": "°F", "wind_speed": "m/s", "pressure": "inHg", "precipitation": "in"})[0]
    assert pt.temperature == pytest.approx(5.0) and pt.wind_speed == pytest.approx(36.0)
    assert pt.pressure == pytest.approx(1000.0, abs=0.5) and pt.precipitation == pytest.approx(2.54)


# ------------------------------------------------------------ Plausibilität
def test_clean_point_drops_garbage():
    p = clean_point(HourPoint(time=BASE, temperature=900, humidity=120, wind_speed=10, wind_gust=5, wind_bearing=-90))
    assert p.temperature is None and p.humidity is None
    assert p.wind_gust == 10 and p.wind_bearing == 270


def test_filter_outliers():
    keep, bad = filter_outliers({"a": 5.0, "b": 5.5, "c": 25.0}, 4.0)
    assert bad == {"c"} and set(keep) == {"a", "b"}
    keep, bad = filter_outliers({"a": 5.0, "b": 25.0}, 4.0, ref=6.0)
    assert bad == {"b"}
    keep, bad = filter_outliers({"a": 5.0, "b": 25.0}, 4.0)
    assert not bad  # ohne Referenz keine Entscheidung


def test_station_checks():
    p = PARAMS
    ens = {"temperature": 5.0, "humidity": 80.0, "pressure": 993.0}
    now = NOW
    r = StationReading(values={"temperature": 99.0, "humidity": 85.0, "pressure": 964.0, "wind_speed": 12.0},
                       ages_s={"temperature": 10, "humidity": 10, "pressure": 10, "wind_speed": 10})
    c = check_station(r, p, CORE, ens, {}, now, "absolute")
    assert c.flags["temperature"] == "range" and "temperature" not in c.values
    assert c.flags["humidity"] == "ok" and c.flags["pressure"] == "ok"
    assert c.values["pressure"] == pytest.approx(993.0, abs=2.0)

    r.ages_s["wind_speed"] = 3 * 3600  # Wind nach 30 min veraltet
    r.values["temperature"] = 5.0
    c = check_station(r, p, CORE, ens, {}, now, "absolute")
    assert c.flags["wind_speed"] == "stale"

    r.values["temperature"] = 20.0  # +15 K gegenüber Anbietern
    assert check_station(r, p, CORE, ens, {}, now, "absolute").flags["temperature"] == "deviates"

    r.values["temperature"] = 5.5
    prev = {"temperature": (-12.0, now - timedelta(minutes=10))}  # Sprung 17 K in 10 min
    assert check_station(r, p, CORE, {}, prev, now, "absolute").flags["temperature"] == "jump"

    assert check_station(None, p, CORE, ens, {}, now, None).flags["temperature"] == "missing"


def test_gust_never_below_wind():
    r = StationReading(values={"wind_speed": 20.0, "wind_gust": 12.0}, ages_s={})
    c = check_station(r, PARAMS, {"wind_speed", "wind_gust"}, {}, {}, NOW, None)
    assert c.values["wind_gust"] == 20.0


def test_illuminance_converted():
    r = StationReading(values={"illuminance": 63350.0}, ages_s={"illuminance": 5})
    c = check_station(r, PARAMS, {"illuminance"}, {}, {}, NOW, None)
    assert c.values["radiation"] == pytest.approx(500.0, rel=0.01)


def test_pressure_mode_auto():
    p = FusionParams(elevation=250.0)
    assert resolve_pressure_mode(964.0, 7.0, 993.0, p, None) == "absolute"
    assert resolve_pressure_mode(993.0, 7.0, 993.5, p, None) == "msl"
    assert resolve_pressure_mode(993.0, 7.0, None, p, None) is None
    assert resolve_pressure_mode(993.0, 7.0, 993.5, FusionParams(elevation=250.0, pressure_mode="absolute"), None) == "absolute"
    assert resolve_pressure_mode(1013.0, 10.0, 1012.0, FusionParams(elevation=5.0), None) == "msl"


# ------------------------------------------------------------------- Fusion
def test_fusion_applies_station_delta_and_decays():
    (res, _), st = run([prov("a"), prov("b", dt=1.0), prov("c", dt=-0.5)], station())
    assert res.quality == "full"
    assert res.pressure_mode == "absolute"
    assert res.current["temperature"] == 7.0 and res.current_source["temperature"] == "station"
    assert res.current["pressure"] == pytest.approx(993.0, abs=2.0)
    h0, h24 = res.hourly[0], res.hourly[24]
    # Anbieter-Mittel ≈ 5.17 °C, Station 7.0 -> Versatz ~1.8 K liegt jetzt an
    assert h0.temperature == pytest.approx(7.0, abs=0.1)
    assert h0.corrected


def test_instant_offset_decays_towards_persistent():
    state = FusionState()
    state.bias["temperature"] = 0.0
    state.updated["bias:temperature"] = (NOW - timedelta(minutes=5)).isoformat()
    (res, _), _ = run([prov("a")], station(temperature=8.0), state)
    # Versatz jetzt ~3 K (Station 8 vs. Anbieter 5), klingt mit tau=12 h ab
    t0, t12, t72 = res.hourly[0].temperature, res.hourly[12].temperature, res.hourly[72].temperature
    assert t0 == pytest.approx(8.0, abs=0.3)
    assert t0 - 5 > t12 - 5 > t72 - 5
    assert t72 == pytest.approx(5.0 + state.bias["temperature"], abs=0.2)


def test_outlier_provider_is_rejected():
    (res, _), _ = run([prov("a"), prov("b", dt=0.3), prov("crazy", dt=25.0)], station(temperature=5.2))
    assert 4.5 < res.hourly[30].temperature < 6.5


def test_weights_follow_error():
    state = FusionState()
    state.mae = {"good": {"temperature": 0.4, "humidity": 3, "pressure": 0.5, "wind_speed": 2},
                 "bad": {"temperature": 4.0, "humidity": 15, "pressure": 4.0, "wind_speed": 12}}
    state.mae_n = {n: {v: 100 for v in CORE} for n in state.mae}
    w = compute_weights([prov("good"), prov("bad")], state, PARAMS, NOW)
    assert w["temperature"]["good"] > 3 * w["temperature"]["bad"]
    best = compute_weights([prov("good"), prov("bad")], state, FusionParams(weighting="best"), NOW)
    assert best["temperature"]["bad"] < 0.01
    eq = compute_weights([prov("good"), prov("bad")], state, FusionParams(weighting="equal"), NOW)
    assert eq["temperature"]["good"] == eq["temperature"]["bad"]


def test_mae_is_learned_and_best_provider_found():
    state = FusionState()
    now = NOW
    for i in range(40):
        t = now + timedelta(minutes=5 * i)
        ps = [prov("close", dt=2.0), prov("far", dt=-3.0)]  # Station 7 °C, close = 7 °C
        for p in ps:
            p.fetched_at = t - timedelta(minutes=10)
        run_fusion(ps, station(), state, PARAMS, t, TZ, None, set(CORE))
    assert state.mae["close"]["temperature"] < state.mae["far"]["temperature"]
    (res, _), _ = run([prov("close", dt=2.0), prov("far", dt=-3.0)], station(), state)
    assert res.best_provider == "close"
    assert res.provider_weights["temperature"]["close"] > res.provider_weights["temperature"]["far"]


def test_station_down_uses_providers_only():
    (res, _), _ = run([prov("a"), prov("b")], None)
    assert res.quality == "providers_only"
    assert res.current_source["temperature"] == "forecast"
    assert res.current["temperature"] == pytest.approx(5.0, abs=0.01)
    assert res.hourly and res.daily


def test_providers_down_uses_station_only():
    # Bezugsart des Drucks schon früher gelernt (wird im Store gespeichert)
    state = FusionState(pressure_mode="absolute")
    (res, _), _ = run([], station(), state)
    assert res.quality == "station_only"
    assert res.current["temperature"] == 7.0
    assert res.hourly == [] and res.daily == []
    assert res.current["pressure"] == pytest.approx(993.0, abs=2.0)


def test_pressure_unresolved_is_not_shown_wrong():
    # Neustart ohne Anbieter, Bezugsart unbekannt, Station auf 250 m: lieber nichts als falsch
    (res, _), _ = run([], station())
    assert res.station_flags["pressure"] == "unresolved"
    assert "pressure" not in res.current
    assert res.current["temperature"] == 7.0
    # Stellt der Nutzer die Bezugsart in den Optionen fest ein, geht es sofort
    (res, _), _ = run([], station(), params=FusionParams(elevation=250.0, pressure_mode="absolute"))
    assert res.current["pressure"] == pytest.approx(993.0, abs=2.0)


def test_everything_down():
    (res, _), _ = run([], None)
    assert res.quality == "unavailable" and res.current == {}


def test_stale_provider_ignored_and_degraded():
    old = prov("old", age_min=13 * 60)
    (res, _), _ = run([prov("a"), old], station(), expected=2)
    assert res.used_providers == ["a"]
    assert res.quality == "degraded"


def test_garbage_station_falls_back_to_forecast():
    (res, _), _ = run([prov("a"), prov("b")], station(temperature=-80.0, humidity=300.0))
    assert res.station_flags["temperature"] == "range"
    assert res.current_source["temperature"] == "forecast"
    assert res.current["temperature"] == pytest.approx(5.0, abs=0.01)
    assert res.current_source["wind_speed"] == "station"
    assert res.quality == "full"  # Druck + Wind ok


def test_rain_nowcast_and_dry_damping():
    provs = [prov("a", precip=0.0), prov("b", precip=0.0)]
    (res, _), _ = run(provs, station(rain_rate=3.0))
    assert res.hourly[0].precipitation == pytest.approx(3.0, abs=0.05)
    assert res.hourly[0].condition in {"rainy", "pouring"}
    assert res.hourly[0].precip_prob == 100.0 or res.hourly[0].precip_prob > 90
    assert res.hourly[10].precipitation == pytest.approx(0.0, abs=0.05)
    assert res.current["condition"] == "rainy"

    wet = [prov("a", precip=2.0), prov("b", precip=2.0)]
    (res_dry, _), _ = run(wet, station(rain_rate=0.0))
    assert res_dry.hourly[0].precipitation == pytest.approx(0.6, abs=0.1)  # gedämpft
    assert res_dry.hourly[12].precipitation == pytest.approx(2.0, abs=0.2)  # später wieder Modell


def test_rain_ratio_learns_from_24h_totals():
    state = FusionState()
    # Modell: 0,5 mm/h in den letzten 24 h = 12 mm; Station meldet 24 mm -> Faktor 2
    ps = [prov("a", precip=0.5)]
    st = station(rain_24h=24.0)
    for i in range(30):
        t = NOW + timedelta(minutes=10 * i)
        ps[0].fetched_at = t - timedelta(minutes=5)
        run_fusion(ps, st, state, PARAMS, t, TZ, None, set(CORE) | {"rain_24h"})
    assert 1.5 < state.rain_ratio <= 2.0
    (res, _), _ = run([prov("a", precip=0.5)], station(), state)
    assert res.hourly[1].precipitation > 0.5 * 1.3


def test_condition_vote_prefers_rain_majority():
    assert vote_condition([("rainy", 1), ("cloudy", 1), ("rainy", 1)]) == "rainy"
    assert vote_condition([("cloudy", 2), ("rainy", 1)]) == "cloudy"
    assert vote_condition([("lightning-rainy", 1), ("rainy", 1)]) == "lightning-rainy"
    assert vote_condition([]) is None


def test_daily_and_pv_outputs():
    (res, _), _ = run([prov("a"), prov("b")], station())
    d0 = res.daily[0]
    assert d0["local_date"] == "2026-11-27"
    assert d0["templow"] <= d0["temperature"]
    assert len(res.daily) >= 7
    assert all(h.radiation is not None for h in res.hourly[:48])  # aus Bewölkung geschätzt
    night = [h for h in res.hourly[:24] if h.time.hour in (0, 1, 23)]
    assert all(h.radiation == 0 for h in night)


def test_condition_night_mapping():
    p = prov("a", cond="sunny")
    (res, _), _ = run([p], None, now=datetime(2026, 11, 27, 22, 10, tzinfo=timezone.utc))
    assert res.current["condition"] == "clear-night"
    (res, _), _ = run([p], None, now=datetime(2026, 11, 27, 11, 10, tzinfo=timezone.utc))
    assert res.current["condition"] == "sunny"


def test_state_roundtrip_and_corrupt_store():
    st = FusionState(bias={"temperature": 1.2}, rain_ratio=1.3, pressure_mode="absolute")
    st.updated["x"] = "2026-01-01T00:00:00+00:00"
    assert FusionState.from_dict(st.to_dict()) == st
    assert FusionState.from_dict({"bias": {"temperature": "kaputt"}}) == FusionState()
    assert FusionState.from_dict(None) == FusionState()


def test_no_nan_in_output():
    (res, _), _ = run([prov("a")], station())
    for h in res.hourly:
        for v in (h.temperature, h.humidity, h.pressure, h.wind_speed, h.precipitation, h.radiation):
            assert v is None or math.isfinite(v)


# ------------------------------------------------ „Regen erkannt“-Schalter (0.3.0)
def test_rain_detected_switch_sets_condition():
    provs = [prov("a", precip=0.0), prov("b", precip=0.0)]
    (res, _), _ = run(provs, station(rain_detected=1.0))
    assert res.current["condition"] == "rainy" and res.current_source["condition"] == "station"
    assert res.hourly[0].precip_prob is not None and res.hourly[0].precip_prob > 90
    (res_s, _), _ = run(provs, station(rain_detected=1.0, temperature=-1.0))
    assert res_s.current["condition"] == "snowy"
    # Schalter „aus“ behauptet nichts: Prognose bleibt maßgeblich (keine Dämpfung wie bei Rate 0)
    wet = [prov("a", precip=2.0), prov("b", precip=2.0)]
    (res_off, _), _ = run(wet, station(rain_detected=0.0))
    assert res_off.hourly[0].precipitation == pytest.approx(2.0, abs=0.2)
    assert res_off.current_source["condition"] == "forecast"
    # Rate hat Vorrang vor dem Schalter
    (res_rate, _), _ = run(provs, station(rain_rate=5.0, rain_detected=1.0))
    assert res_rate.current["condition"] == "pouring"
