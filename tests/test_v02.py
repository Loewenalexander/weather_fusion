"""Tests für Version 0.2: UV, Sicht, Taupunkt, Online-Prognose, Astronomie, Stationsverlauf."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import astral
import astral.sun
import pytest

from custom_components.weather_fusion.fusion.engine import run_fusion
from custom_components.weather_fusion.fusion.history import StationHistory
from custom_components.weather_fusion.fusion.models import (
    FusionParams,
    FusionState,
    HourPoint,
    ProviderForecast,
    StationReading,
)
from custom_components.weather_fusion.fusion.providers import (
    parse_brightsky,
    parse_ha_forecast,
    parse_metno,
    parse_open_meteo,
)
from custom_components.weather_fusion.fusion.units import (
    clear_sky_uvi,
    cloud_factor,
    moon_phase,
    sun_times,
)
from custom_components.weather_fusion.station_discovery import EntityInfo, classify

TZ = ZoneInfo("Europe/Berlin")
NOW = datetime(2026, 11, 27, 12, 20, tzinfo=timezone.utc)
BASE = datetime(2026, 11, 27, 0, 0, tzinfo=timezone.utc)
CORE = {"temperature", "humidity", "pressure", "wind_speed"}
PARAMS = FusionParams(elevation=250.0, latitude=50.83, longitude=9.79)


def prov(name, dt=0.0, uv=None, vis=None, hours=200):
    start = BASE - timedelta(hours=30)
    pts = [
        HourPoint(
            time=start + timedelta(hours=i),
            temperature=5 + dt, humidity=80, pressure=993, wind_speed=10, wind_gust=20,
            wind_bearing=200, cloud_cover=70, precipitation=0.0, condition="cloudy",
            uv_index=uv, visibility=vis,
        )
        for i in range(hours)
    ]
    return ProviderForecast(name, NOW - timedelta(minutes=30), pts)


def station(**kw):
    vals = {"temperature": 7.0, "humidity": 85.0, "pressure": 964.0, "wind_speed": 14.0,
            "wind_gust": 25.0, "wind_bearing": 210.0}
    vals.update(kw)
    return StationReading(values=vals, ages_s={k: 60.0 for k in vals})


def run(provs, reading, state=None):
    state = state or FusionState()
    res, _ = run_fusion(provs, reading, state, PARAMS, NOW, TZ, None, set(CORE), None)
    return res


# ------------------------------------------------------------------- Astronomie
@pytest.mark.parametrize("day", [date(2026, 1, 15), date(2026, 3, 20), date(2026, 6, 21), date(2026, 9, 23), date(2026, 12, 21)])
def test_sun_times_match_astral(day):
    rise, sset = sun_times(50.9, 9.8, day, TZ)
    ref = astral.sun.sun(astral.LocationInfo("x", "y", "Europe/Berlin", 50.9, 9.8).observer, date=day, tzinfo=TZ)
    assert abs((rise - ref["sunrise"]).total_seconds()) < 4 * 60
    assert abs((sset - ref["sunset"]).total_seconds()) < 4 * 60


def test_sun_times_polar_and_far_zone():
    assert sun_times(78.2, 15.6, date(2026, 6, 21), ZoneInfo("Arctic/Longyearbyen")) == (None, None)
    z = ZoneInfo("Pacific/Auckland")
    rise, sset = sun_times(-36.8, 174.7, date(2026, 11, 27), z)
    assert rise.astimezone(z).date() == date(2026, 11, 27) and sset.astimezone(z).date() == date(2026, 11, 27)


def test_moon_phase_known_dates():
    full, name = moon_phase(datetime(2024, 1, 25, 17, 54, tzinfo=timezone.utc))
    assert abs(full - 0.5) * 29.53 < 1.0 and name == "full_moon"
    new, name = moon_phase(datetime(2024, 1, 11, 11, 57, tzinfo=timezone.utc))
    assert min(new, 1 - new) * 29.53 < 1.0 and name == "new_moon"


def test_uv_estimate_helpers():
    assert clear_sky_uvi(-5) == 0.0
    assert 7.0 < clear_sky_uvi(60) < 10.5  # Mitteleuropa, hoher Sonnenstand
    assert cloud_factor(0) == 1.0 and cloud_factor(100) == pytest.approx(0.25)
    assert cloud_factor(None) == 1.0


# ---------------------------------------------------------------------- Parser
def test_open_meteo_uv_and_visibility():
    times = ["2026-11-27T10:00", "2026-11-27T11:00", "2026-11-27T12:00"]
    pts = parse_open_meteo({"hourly": {
        "time": times, "temperature_2m": [1, 2, 3],
        "uv_index": [0.0, 1.5, 2.5], "visibility": [24000, 10000, None],
    }})
    # UV = Mittel der vorangegangenen Stunde -> auf den Stundenbeginn davor gelegt
    assert [p.uv_index for p in pts] == [1.5, 2.5, None]
    assert pts[0].visibility == 24.0 and pts[1].visibility == 10.0 and pts[2].visibility is None


def test_open_meteo_without_new_fields_still_works():
    pts = parse_open_meteo({"hourly": {"time": ["2026-11-27T10:00"], "temperature_2m": [1]}})
    assert pts[0].uv_index is None and pts[0].visibility is None


def test_metno_complete_uv_only_for_hourly_steps():
    def entry(t, uvc, nxt):
        return {"time": t, "data": {"instant": {"details": {
            "air_temperature": 5.0, "cloud_area_fraction": 100.0, "ultraviolet_index_clear_sky": uvc}},
            nxt: {"summary": {"symbol_code": "cloudy"}, "details": {"precipitation_amount": 0.0}}}}
    data = {"properties": {"timeseries": [
        entry("2026-11-27T10:00:00Z", 1.0, "next_1_hours"),
        entry("2026-11-27T11:00:00Z", 1.2, "next_1_hours"),
        entry("2026-11-27T12:00:00Z", 1.2, "next_6_hours"),
        entry("2026-11-27T18:00:00Z", 0.0, "next_6_hours"),
    ]}}
    pts = {p.time.hour: p for p in parse_metno(data)}
    assert pts[10].uv_index == pytest.approx(1.0 * 0.25)  # 100 % Wolken -> Faktor 0,25
    assert pts[12].uv_index is None and pts[14].uv_index is None  # 6-h-Schritt: keine Mischung über die Nacht


def test_brightsky_visibility_meters_to_km():
    d = {"weather": [{"timestamp": "2026-11-27T10:00:00+00:00", "temperature": 3, "visibility": 18000},
                     {"timestamp": "2026-11-27T11:00:00+00:00", "temperature": 3}]}
    pts = parse_brightsky(d)
    assert pts[0].visibility == 18.0 and pts[1].visibility is None


def test_ha_entity_uv():
    pts = parse_ha_forecast([{"datetime": "2026-11-27T10:00:00+00:00", "temperature": 3, "uv_index": 2}],
                            {"temperature": "°C"})
    assert pts[0].uv_index == 2.0


# ------------------------------------------------------------------ Fusion: UV
def test_uv_from_provider_is_used_and_not_flagged():
    res = run([prov("a", uv=2.0), prov("b", uv=4.0)], station())
    h = res.hourly[0]
    assert h.uv_index == pytest.approx(3.0) and not h.uv_estimated
    assert res.current["uv_index"] == pytest.approx(3.0, abs=0.2)
    assert res.current_source["uv_index"] == "forecast"


def test_uv_estimated_when_no_provider_has_it():
    res = run([prov("a"), prov("b")], station())
    assert res.hourly[0].uv_estimated
    assert 0.2 < res.current["uv_index"] < 1.0  # Mitte November, ~16° Sonnenhöhe, 70 % Wolken
    assert res.current_source["uv_index"] == "estimate"
    night = next(h for h in res.hourly if h.time.hour == 2)
    assert night.uv_index == 0.0


def test_station_uv_sets_current_and_scales_forecast():
    res = run([prov("a", uv=1.0), prov("b", uv=1.0)], station(uv_index=2.0))
    assert res.current["uv_index"] == 2.0 and res.current_source["uv_index"] == "station"
    assert res.hourly[0].uv_index == pytest.approx(2.0, abs=0.1)  # Verhältnis Station/Anbieter wirkt sofort
    assert res.hourly[48].uv_index == pytest.approx(1.0, abs=0.15)  # klingt ab
    assert res.online_hourly[0].uv_index == pytest.approx(1.0)  # Online-Prognose bleibt unberührt


def test_implausible_station_uv_ignored():
    res = run([prov("a", uv=1.0)], station(uv_index=80.0))
    assert res.current_source["uv_index"] != "station"


# ------------------------------------------------- Online-Prognose ohne Abgleich
def test_online_forecast_is_uncorrected_and_fusion_is_corrected():
    res = run([prov("a", dt=0.0), prov("b", dt=0.4)], station(temperature=7.0))
    assert res.current["temperature"] == 7.0  # Station
    assert res.online_current["temperature"] == pytest.approx(5.2, abs=0.05)  # reines Anbieter-Mittel
    corrected = res.hourly[1].temperature
    raw = res.online_hourly[1].temperature
    assert raw == pytest.approx(5.2, abs=0.05)
    assert corrected - raw > 1.0  # Abweichung der Station ist eingerechnet
    assert len(res.online_hourly) == len(res.hourly)
    assert res.online_daily and res.online_daily[0]["temperature"] is not None


def test_online_only_without_station():
    res = run([prov("a")], None)
    assert res.quality == "providers_only"
    assert res.current["temperature"] == pytest.approx(res.online_current["temperature"], abs=0.01)


def test_dew_point_and_feels_like_follow_corrected_values():
    res = run([prov("a"), prov("b")], station(temperature=7.0, humidity=85.0))
    h = res.hourly[1]
    assert h.dew_point is not None and h.dew_point < h.temperature
    assert h.apparent_temperature is not None
    assert res.current["dew_point"] == pytest.approx(4.7, abs=0.2)  # Magnus bei 7 °C / 85 %
    assert res.current_source["dew_point"] == "station"
    # Online-Kopie rechnet mit ihren eigenen (unkorrigierten) Werten
    assert res.online_hourly[1].dew_point != pytest.approx(h.dew_point, abs=0.05)
    day = res.daily[0]
    assert day["uv_index"] is not None and day["dew_point"] is not None


def test_visibility_and_astro_in_result():
    res = run([prov("a", vis=12.0), prov("b", vis=8.0)], station())
    assert res.current["visibility"] == pytest.approx(10.0, abs=0.5)
    a = res.astro
    assert a["sunrise"] < a["sunset"] and 7.0 < a["daylight_h"] < 9.0  # Ende November in Bebra
    assert a["moon_name"] in ("waning_gibbous", "last_quarter", "waning_crescent", "full_moon")
    assert res.station_now["temperature"] == 7.0 and res.station_now["pressure"] == pytest.approx(993, abs=3)


def test_rain_last_24h_exposed_from_station():
    res = run([prov("a")], station(rain_24h=3.4))
    assert res.current["rain_24h"] == 3.4 and res.current_source["rain_24h"] == "station"


# --------------------------------------------------------------- Stationsverlauf
def test_history_hourly_means_and_rain():
    h = StationHistory()
    t0 = datetime(2026, 11, 27, 10, 5, tzinfo=timezone.utc)
    h.add(t0, {"temperature": 4.0, "wind_gust": 10, "wind_bearing": 350}, rain_total=100.0)
    h.add(t0 + timedelta(minutes=20), {"temperature": 6.0, "wind_gust": 18, "wind_bearing": 10}, rain_total=100.6)
    h.add(t0 + timedelta(minutes=40), {"temperature": 5.0, "wind_gust": 12}, rain_total=100.9)
    rows = h.to_list(t0 + timedelta(minutes=45), 24)
    assert len(rows) == 1
    r = rows[0]
    assert r["temperature"] == 5.0 and r["wind_gust"] == 18
    assert r["wind_bearing"] in (0, 360) or r["wind_bearing"] < 2 or r["wind_bearing"] > 358  # Vektormittel um Nord
    assert r["precipitation"] == pytest.approx(0.9, abs=0.01)


def test_history_ignores_counter_reset_and_rate_fallback():
    h = StationHistory()
    t = datetime(2026, 11, 27, 10, 0, tzinfo=timezone.utc)
    h.add(t, {}, rain_total=500.0)
    h.add(t + timedelta(minutes=10), {}, rain_total=0.0)  # Reset -> kein negativer/riesiger Regen
    assert h.to_list(t + timedelta(minutes=11))[0]["precipitation"] == 0.0
    g = StationHistory()
    g.add(t, {}, rain_rate=6.0)
    g.add(t + timedelta(minutes=10), {}, rain_rate=6.0)
    assert g.to_list(t + timedelta(minutes=11))[0]["precipitation"] == pytest.approx(1.0, abs=0.01)


def test_history_prunes_and_roundtrips():
    h = StationHistory()
    t = datetime(2026, 11, 20, 0, 0, tzinfo=timezone.utc)
    for i in range(0, 24 * 8, 2):
        h.add(t + timedelta(hours=i), {"temperature": float(i)})
    assert len(h.buckets) <= 49
    h2 = StationHistory.from_dict(h.to_dict())
    assert h2.to_list(t + timedelta(hours=24 * 8), 24) == h.to_list(t + timedelta(hours=24 * 8), 24)
    assert StationHistory.from_dict({"buckets": {"kaputt": 1}}).buckets == {}
    assert StationHistory.from_dict(None).buckets == {}


# --------------------------------------------------------------- Stationserkennung
@pytest.mark.parametrize(
    "eid,unit,expected",
    [
        ("sensor.ws90_uv_index", "UV index", "uv_index"),
        ("sensor.gw2000_uv_index", None, "uv_index"),
        ("sensor.wetterstation_uvi", None, "uv_index"),
        ("sensor.ws90_solar_radiation", "W/m²", "radiation"),
        ("sensor.ws90_temperature", "°C", "temperature"),
    ],
)
def test_classify_uv(eid, unit, expected):
    assert classify(EntityInfo(entity_id=eid, unit=unit, name=eid.split(".")[1])) == expected
