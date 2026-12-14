"""Tests: Stationserkennung, Regenzähler, Speicherformat, API-Abrufe."""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone

import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.weather_fusion import api
from custom_components.weather_fusion.fusion import rain
from custom_components.weather_fusion.fusion.models import HourPoint, ProviderForecast
from custom_components.weather_fusion.fusion.serialize import provider_from_dict, provider_to_dict
from custom_components.weather_fusion.station_discovery import (
    EntityInfo,
    candidate_devices,
    classify,
    guess_mapping,
)

T0 = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)


def ws90():
    d = "dev1"
    return [
        EntityInfo("sensor.ws_temperature", "temperature", "°C", "Temperature", device_id=d),
        EntityInfo("sensor.ws_dew_point", "temperature", "°C", "Dew point", device_id=d),
        EntityInfo("sensor.ws_feels_like", "temperature", "°C", "Feels like", device_id=d),
        EntityInfo("sensor.ws_humidity", "humidity", "%", "Humidity", device_id=d),
        EntityInfo("sensor.ws_pressure", "pressure", "hPa", "Pressure", device_id=d),
        EntityInfo("sensor.ws_wind_speed", None, "km/h", "Wind speed", device_id=d),
        EntityInfo("sensor.ws_wind_gust_speed", None, "km/h", "Wind gust", device_id=d),
        EntityInfo("sensor.ws_wind_direction", None, "°", "Wind direction", device_id=d),
        EntityInfo("sensor.ws_rain_rate", "precipitation_intensity", "mm/h", "Rain rate", device_id=d),
        EntityInfo("sensor.ws_rain_total", "precipitation", "mm", "Rain total", device_id=d),
        EntityInfo("sensor.ws_illuminance", "illuminance", "lx", "Illuminance", device_id=d),
        EntityInfo("sensor.ws_battery", "battery", "%", "Battery", device_id=d),
        EntityInfo("sensor.ws_linkquality", None, "lqi", "Linkquality", device_id=d),
    ]


def test_guess_mapping_picks_right_sensors():
    m = guess_mapping(ws90())
    assert m["temperature"] == "sensor.ws_temperature"  # nicht Taupunkt / gefühlte Temperatur
    assert m["humidity"] == "sensor.ws_humidity"
    assert m["pressure"] == "sensor.ws_pressure"
    assert m["wind_speed"] == "sensor.ws_wind_speed"
    assert m["wind_gust"] == "sensor.ws_wind_gust_speed"
    assert m["wind_bearing"] == "sensor.ws_wind_direction"
    assert m["rain_rate"] == "sensor.ws_rain_rate" and m["rain_total"] == "sensor.ws_rain_total"
    assert m["illuminance"] == "sensor.ws_illuminance"
    assert "battery" not in m.values()


def test_classify_german_names_and_noise():
    assert classify(EntityInfo("sensor.x", None, "m/s", "Windgeschwindigkeit")) == "wind_speed"
    assert classify(EntityInfo("sensor.x", None, "m/s", "Windböe")) == "wind_gust"
    assert classify(EntityInfo("sensor.x", None, "°", "Windrichtung")) == "wind_bearing"
    assert classify(EntityInfo("sensor.x", None, "mm", "Regen heute")) is None
    assert classify(EntityInfo("sensor.x", None, "mm", "Regen 24h")) == "rain_24h"
    assert classify(EntityInfo("sensor.heizung_temp", "temperature", "°C", "Innentemperatur Indoor")) is None
    assert classify(EntityInfo("sensor.pv_power", "power", "W", "PV")) is None


def test_candidate_devices_ignores_unrelated():
    infos = ws90() + [EntityInfo("sensor.lamp_power", "power", "W", "Power", device_id="lamp"),
                      EntityInfo("sensor.fridge_temperature", "temperature", "°C", "Temperature", device_id="fridge")]
    cands = candidate_devices(infos)
    assert set(cands) == {"dev1"}  # Kühlschrank hat nur Temperatur -> keine Wetterstation


def test_rain_rolling_24h_and_reset():
    hist: list = []
    total = 100.0
    for i in range(0, 26 * 60, 10):  # alle 10 Minuten, 0,01 mm je Schritt = 1,44 mm/24 h
        t = T0 + timedelta(minutes=i)
        total += 0.01
        hist = rain.add_sample(hist, t, total)
    now = T0 + timedelta(hours=26)
    assert rain.rolling_24h(hist, now, total) == pytest.approx(1.44, abs=0.1)
    assert rain.rolling_24h(hist[-5:], now, total) is None  # nur junge Messpunkte: zu wenig Verlauf
    hist = rain.add_sample(hist, now + timedelta(minutes=10), 0.0)  # Zähler zurückgesetzt
    assert len(hist) == 1


def test_provider_serialization_roundtrip():
    p = ProviderForecast("x", T0, [HourPoint(time=T0, temperature=1.5, condition="rainy", precipitation=0.3)])
    q = provider_from_dict("x", provider_to_dict(p))
    assert q is not None and q.points[0].temperature == 1.5 and q.points[0].condition == "rainy"
    assert provider_from_dict("x", {"points": "kaputt"}) is None
    assert provider_from_dict("x", {}) is None


async def test_metno_conditional_request(hass, aioclient_mock: AiohttpClientMocker):
    from aiohttp import ClientSession  # noqa: F401
    from homeassistant.helpers.aiohttp_client import async_get_clientsession

    body = {"properties": {"timeseries": [{"time": "2026-11-27T12:00:00Z", "data": {
        "instant": {"details": {"air_temperature": 4.0}},
        "next_1_hours": {"summary": {"symbol_code": "cloudy"}, "details": {"precipitation_amount": 0.0}}}}]}}
    aioclient_mock.get(re.compile(r"https://api\.met\.no/.*"), json=body, headers={"Last-Modified": "Fri, 27 Nov 2026 12:00:00 GMT"})
    session = async_get_clientsession(hass)
    pts, lm = await api.fetch_metno(session, 50.83, 9.79, "me@example.org", None)
    assert pts and pts[0].temperature == 4.0 and lm == "Fri, 27 Nov 2026 12:00:00 GMT"
    req = aioclient_mock.mock_calls[0]
    assert "me@example.org" in req[3]["User-Agent"]
    assert "lat=50.8300" in str(req[1]) and "lon=9.7900" in str(req[1])  # höchstens 4 Nachkommastellen

    aioclient_mock.clear_requests()
    aioclient_mock.get(re.compile(r"https://api\.met\.no/.*"), status=304)
    pts, lm2 = await api.fetch_metno(session, 50.83, 9.79, "me@example.org", lm)
    assert pts is None and lm2 == lm
    assert aioclient_mock.mock_calls[0][3]["If-Modified-Since"] == lm


async def test_brightsky_and_errors(hass, aioclient_mock: AiohttpClientMocker):
    from homeassistant.helpers.aiohttp_client import async_get_clientsession

    session = async_get_clientsession(hass)
    rows = [{"timestamp": "2026-11-27T12:00:00+00:00", "temperature": 5.0, "icon": "cloudy"},
            {"timestamp": "2026-11-27T13:00:00+00:00", "temperature": 6.0, "icon": "rain", "precipitation": 0.2}]
    aioclient_mock.get(re.compile(r"https://api\.brightsky\.dev/weather.*"), json={"weather": rows})
    pts = await api.fetch_brightsky(session, 50.83, 9.79, date(2026, 11, 27))
    assert len(pts) == 2 and "date=2026-11-26" in str(aioclient_mock.mock_calls[0][1])

    aioclient_mock.clear_requests()
    aioclient_mock.get(re.compile(r"https://api\.brightsky\.dev/weather.*"), status=503)
    with pytest.raises(api.ProviderError):
        await api.fetch_brightsky(session, 50.83, 9.79, date(2026, 11, 27))
    aioclient_mock.clear_requests()
    aioclient_mock.get(re.compile(r"https://api\.brightsky\.dev/weather.*"), json={"weather": []})
    with pytest.raises(api.ProviderError):
        await api.fetch_brightsky(session, 50.83, 9.79, date(2026, 11, 27))


# --------------------------------------------------- Regenrate aus dem Zähler (0.2.1)
def test_recent_rate_from_counter():
    from datetime import datetime, timedelta, timezone
    now = datetime(2026, 12, 13, 22, 0, tzinfo=timezone.utc)
    # noch kein ausreichend alter Messpunkt -> unbekannt
    assert rain.recent_rate([], now, 10.0) is None
    assert rain.recent_rate([(now - timedelta(minutes=3), 10.0)], now, 10.4) is None
    # 0,4 mm in 20 min -> 1,2 mm/h
    hist = [(now - timedelta(minutes=20), 10.0)]
    assert rain.recent_rate(hist, now, 10.4) == pytest.approx(1.2, abs=0.01)
    # ein Kippschritt (0,2 mm) in 10 min wird nicht überschätzt (Spanne mind. 20 min)
    hist = [(now - timedelta(minutes=10), 10.0)]
    assert rain.recent_rate(hist, now, 10.2) == pytest.approx(0.6, abs=0.01)
    # Zähler unverändert / Rauschen -> 0
    assert rain.recent_rate([(now - timedelta(minutes=25), 10.0)], now, 10.0) == 0.0
    assert rain.recent_rate([(now - timedelta(minutes=25), 10.0)], now, 10.02) == 0.0
    # zu alte Messpunkte (> 40 min) zählen nicht
    assert rain.recent_rate([(now - timedelta(minutes=90), 10.0)], now, 12.0) is None
    # der älteste Punkt im Fenster ist die Basis
    hist = [(now - timedelta(minutes=35), 10.0), (now - timedelta(minutes=15), 10.3)]
    assert rain.recent_rate(hist, now, 10.6) == pytest.approx(0.6 / (35 / 60), abs=0.01)


def test_binary_rain_sensor_is_discovered():
    d = "dev1"
    infos = [
        EntityInfo("sensor.ws_temperature", "temperature", "°C", "Temperature", device_id=d),
        EntityInfo("sensor.ws_humidity", "humidity", "%", "Humidity", device_id=d),
        EntityInfo("binary_sensor.ws_rain_detected", None, None, "Regen erkannt", device_id=d),
        EntityInfo("binary_sensor.flur_wasser", "moisture", None, "Wasserleck Flur", device_id="x"),
    ]
    m = guess_mapping(infos)
    assert m["rain_detected"] == "binary_sensor.ws_rain_detected"
    assert "binary_sensor.flur_wasser" not in m.values()  # Leckagemelder ohne Regen-Bezug
