"""Integrationstests in einer echten Home-Assistant-Testumgebung."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker, AiohttpClientMockResponse

from custom_components.weather_fusion.const import (
    CONF_CONTACT,
    CONF_ELEVATION,
    CONF_PRESSURE_MODE,
    CONF_PROVIDERS,
    CONF_STATION,
    CONF_WEATHER_ENTITIES,
    DOMAIN,
)

NOW = datetime(2026, 11, 27, 12, 20, tzinfo=timezone.utc)
STATION = {
    "temperature": "sensor.ws90_temperature",
    "humidity": "sensor.ws90_humidity",
    "pressure": "sensor.ws90_pressure",
    "wind_speed": "sensor.ws90_wind_speed",
    "wind_bearing": "sensor.ws90_wind_direction",
}


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations, freezer):
    freezer.move_to(NOW)
    with patch("custom_components.weather_fusion.add_extra_js_url"), patch(
        "homeassistant.components.http.HomeAssistantHTTP.async_register_static_paths", create=True
    ):
        yield


def open_meteo_payload(dt: float = 0.0, days: int = 8) -> dict:
    start = datetime(2026, 11, 26, 0, 0)
    n = 24 * days
    times = [(start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)]
    return {"hourly": {
        "time": times,
        "temperature_2m": [5.0 + dt] * n, "relative_humidity_2m": [80] * n,
        "precipitation": [0.0] * n, "precipitation_probability": [10] * n,
        "pressure_msl": [993.0] * n, "wind_speed_10m": [10.0] * n, "wind_direction_10m": [200] * n,
        "wind_gusts_10m": [20.0] * n, "cloud_cover": [70] * n, "weather_code": [3] * n,
        "shortwave_radiation": [300 if 8 <= (i % 24) <= 14 else 0 for i in range(n)],
    }}


def mock_open_meteo(mocker: AiohttpClientMocker, fail: bool = False) -> None:
    async def handler(method, url, data):
        if fail:
            return AiohttpClientMockResponse(method, url, status=500)
        models = url.query.get("models")
        dt = {"icon_seamless": 0.0, "ecmwf_ifs025": 0.4}.get(models, 0.2)
        return AiohttpClientMockResponse(method, url, json=open_meteo_payload(dt))

    mocker.get(re.compile(r"https://api\.open-meteo\.com/v1/forecast.*"), side_effect=handler)


def set_station(hass: HomeAssistant, temp="7.0", press="964.0") -> None:
    hass.states.async_set("sensor.ws90_temperature", temp, {"unit_of_measurement": "°C"})
    hass.states.async_set("sensor.ws90_humidity", "85", {"unit_of_measurement": "%"})
    hass.states.async_set("sensor.ws90_pressure", press, {"unit_of_measurement": "hPa"})
    hass.states.async_set("sensor.ws90_wind_speed", "14", {"unit_of_measurement": "km/h"})
    hass.states.async_set("sensor.ws90_wind_direction", "210", {"unit_of_measurement": "°"})


def make_entry(**over) -> MockConfigEntry:
    data = {
        CONF_NAME: "Wetterstation Bebra", CONF_LATITUDE: 50.83, CONF_LONGITUDE: 9.79, CONF_ELEVATION: 250.0,
        CONF_PROVIDERS: ["open_meteo_icon", "open_meteo_ecmwf"], CONF_WEATHER_ENTITIES: [],
        CONF_CONTACT: "", CONF_STATION: STATION, CONF_PRESSURE_MODE: "auto",
    }
    data.update(over)
    return MockConfigEntry(domain=DOMAIN, title="Wetterstation Bebra", data=data, unique_id="50.830,9.790")


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_full_setup_entities_and_values(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    entry = make_entry()
    await setup(hass, entry)

    st = hass.states.get("weather.wetterstation_bebra")
    assert st is not None and st.state == "cloudy"
    assert float(st.attributes["temperature"]) == 7.0  # Station gewinnt
    assert float(st.attributes["pressure"]) == pytest.approx(993.0, abs=2.0)  # absolut -> Meereshöhe
    assert st.attributes["quality"] == "full"
    assert st.attributes["sources"]["temperature"] == "station"
    assert hass.states.get("sensor.wetterstation_bebra_data_quality").state == "full"
    assert float(hass.states.get("sensor.wetterstation_bebra_temperature_offset_station_providers").state) > 1.5
    assert hass.states.get("sensor.wetterstation_bebra_active_providers").state == "2"

    # Standard-HA-Vorhersagedienst funktioniert
    resp = await hass.services.async_call(
        "weather", "get_forecasts", {"type": "hourly", "entity_id": "weather.wetterstation_bebra"},
        blocking=True, return_response=True,
    )
    fc = resp["weather.wetterstation_bebra"]["forecast"]
    assert len(fc) >= 48
    assert fc[0]["temperature"] == pytest.approx(7.0, abs=0.3)  # sofort an Station angeglichen
    # Der Versatz (~1,8 K) klingt mit tau = 12 h ab: nach 24 h bleiben ~0,25 K über dem Anbieter-Mittel (~5,2 °C)
    assert 5.2 < fc[24]["temperature"] < fc[0]["temperature"] - 1.0
    assert fc[24]["temperature"] > fc[72]["temperature"] - 0.01  # und nähert sich weiter an
    daily = (await hass.services.async_call(
        "weather", "get_forecasts", {"type": "daily", "entity_id": "weather.wetterstation_bebra"},
        blocking=True, return_response=True,
    ))["weather.wetterstation_bebra"]["forecast"]
    assert len(daily) >= 7 and "templow" in daily[0]


async def test_pv_service_and_sensors(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    await setup(hass, make_entry())
    resp = await hass.services.async_call(
        DOMAIN, "get_forecast", {"type": "hourly", "hours": 24}, blocking=True, return_response=True
    )
    assert resp["quality"] == "full" and len(resp["forecast"]) == 24
    assert all("ghi_wm2" in x for x in resp["forecast"])
    assert any(x["ghi_wm2"] and x["ghi_wm2"] > 100 for x in resp["forecast"])
    d = await hass.services.async_call(DOMAIN, "get_forecast", {"type": "daily", "hours": 72}, blocking=True, return_response=True)
    assert len(d["forecast"]) == 3
    today = hass.states.get("sensor.wetterstation_bebra_irradiation_today")
    assert today is not None and float(today.state) > 0
    assert len(today.attributes["forecast"]) == 72
    assert hass.states.get("sensor.wetterstation_bebra_solar_irradiance_next_hour") is not None


async def test_providers_down_station_only(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock, fail=True)
    set_station(hass)
    # Bezugsart fest einstellen, weil ohne Anbieter nichts zum Erkennen da ist
    entry = make_entry(**{CONF_PRESSURE_MODE: "absolute"})
    await setup(hass, entry)
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.attributes["quality"] == "station_only"
    assert float(st.attributes["temperature"]) == 7.0
    assert hass.states.get("sensor.wetterstation_bebra_data_quality").state == "station_only"
    coord = entry.runtime_data
    assert set(coord.provider_errors) == {"open_meteo_icon", "open_meteo_ecmwf"}


async def test_station_down_providers_only(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    for e in STATION.values():
        hass.states.async_set(e, "unavailable")
    await setup(hass, make_entry())
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.attributes["quality"] == "providers_only"
    assert float(st.attributes["temperature"]) == pytest.approx(5.1, abs=0.3)
    assert st.attributes["sources"]["temperature"] == "forecast"


async def test_cached_providers_survive_restart_without_network(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, hass_storage):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    entry = make_entry()
    await setup(hass, entry)
    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass_storage  # Lernzustand + Anbieter gespeichert

    aioclient_mock.clear_requests()
    mock_open_meteo(aioclient_mock, fail=True)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.attributes["quality"] in ("full", "degraded")  # aus dem Speicher
    assert len(st.attributes["providers_used"]) == 2


async def test_station_change_triggers_refresh(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    await setup(hass, make_entry())
    assert float(hass.states.get("weather.wetterstation_bebra").attributes["temperature"]) == 7.0
    hass.states.async_set("sensor.ws90_temperature", "8.5", {"unit_of_measurement": "°C"})
    await hass.async_block_till_done()  # Listener plant die gedrosselte Aktualisierung ein
    async_fire_time_changed(hass, NOW + timedelta(seconds=150))  # Drossel (60 s) läuft ab
    await hass.async_block_till_done()
    assert float(hass.states.get("weather.wetterstation_bebra").attributes["temperature"]) == 8.5


async def test_fahrenheit_and_ms_units_converted(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    hass.states.async_set("sensor.ws90_temperature", "44.6", {"unit_of_measurement": "°F"})  # 7 °C
    hass.states.async_set("sensor.ws90_wind_speed", "5", {"unit_of_measurement": "m/s"})  # 18 km/h
    hass.states.async_set("sensor.ws90_pressure", "96400", {"unit_of_measurement": "Pa"})
    await setup(hass, make_entry())
    a = hass.states.get("weather.wetterstation_bebra").attributes
    assert a["temperature"] == pytest.approx(7.0, abs=0.1)
    assert a["wind_speed"] == pytest.approx(18.0, abs=0.2)
    assert a["pressure"] == pytest.approx(993.0, abs=2.0)


# ------------------------------------------------------------------ Config Flow
async def test_config_flow_discovers_station_and_creates_entry(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    ent_reg, dev_reg = er.async_get(hass), dr.async_get(hass)
    cfg = MockConfigEntry(domain="mqtt", title="x")
    cfg.add_to_hass(hass)
    dev = dev_reg.async_get_or_create(config_entry_id=cfg.entry_id, identifiers={("mqtt", "ws90")}, name="Wetterstation Ecowitt WS90")
    for suffix, dc, unit in [
        ("temperature", "temperature", "°C"), ("humidity", "humidity", "%"), ("pressure", "pressure", "hPa"),
        ("wind_speed", None, "km/h"), ("wind_direction", None, "°"), ("dew_point", "temperature", "°C"),
    ]:
        ent_reg.async_get_or_create("sensor", "mqtt", f"ws90_{suffix}", suggested_object_id=f"ws90_{suffix}",
                                    device_id=dev.id, original_device_class=dc, unit_of_measurement=unit)
    other = dev_reg.async_get_or_create(config_entry_id=cfg.entry_id, identifiers={("mqtt", "lamp")}, name="Lampe")
    ent_reg.async_get_or_create("sensor", "mqtt", "lamp_power", suggested_object_id="lamp_power", device_id=other.id, unit_of_measurement="W")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "form" and result["step_id"] == "user"  # Willkommen (nur Beschreibung)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "location"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {
        CONF_NAME: "Bebra", "location": {CONF_LATITUDE: 50.83, CONF_LONGITUDE: 9.79}, CONF_ELEVATION: 250,
    })
    assert result["step_id"] == "provider_mode"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"provider_mode": "custom"})
    assert result["step_id"] == "providers"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {
        CONF_PROVIDERS: ["open_meteo_icon", "open_meteo_ecmwf"], "weighting": "equal",
    })
    assert result["step_id"] == "station"
    schema_default = [k for k in result["data_schema"].schema if k == "device"][0].default()
    dev_reg_id = dev.id
    assert schema_default == dev_reg_id  # Station als erster Vorschlag, Lampe nicht dabei
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"device": dev.id})
    assert result["step_id"] == "station_map"
    keys = {str(k): k for k in result["data_schema"].schema}
    sv = {k: (getattr(keys[k], "description", None) or {}).get("suggested_value") for k in keys}
    assert sv["temperature"] == "sensor.ws90_temperature"  # nicht der Taupunkt
    assert sv["wind_bearing"] == "sensor.ws90_wind_direction"
    assert sv["pressure"] == "sensor.ws90_pressure"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {
        "temperature": "sensor.ws90_temperature", "humidity": "sensor.ws90_humidity",
        "pressure": "sensor.ws90_pressure", "wind_speed": "sensor.ws90_wind_speed",
        "wind_bearing": "sensor.ws90_wind_direction", CONF_PRESSURE_MODE: "auto",
    })
    assert result["type"] == "create_entry"
    assert result["data"][CONF_STATION]["temperature"] == "sensor.ws90_temperature"
    assert result["data"][CONF_PROVIDERS] == ["open_meteo_icon", "open_meteo_ecmwf"]
    assert result["data"]["weighting"] == "equal"


async def test_config_flow_validation_and_no_station(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {})
    r = await hass.config_entries.flow.async_configure(
        r["flow_id"], {CONF_NAME: "X", "location": {CONF_LATITUDE: 1.0, CONF_LONGITUDE: 2.0}, CONF_ELEVATION: 0}
    )
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"provider_mode": "custom"})
    assert r["step_id"] == "providers"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {CONF_PROVIDERS: [], "weighting": "auto"})
    assert r["errors"]["base"] == "no_provider"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {CONF_PROVIDERS: ["met_no"], "weighting": "auto"})
    assert r["errors"][CONF_CONTACT] == "contact_required"
    r = await hass.config_entries.flow.async_configure(
        r["flow_id"], {CONF_PROVIDERS: ["met_no"], CONF_CONTACT: "me@example.org", "weighting": "auto"}
    )
    assert r["step_id"] == "station"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"device": "__none__"})
    assert r["type"] == "create_entry" and r["data"][CONF_STATION] == {}


async def test_config_flow_automatic_providers_need_no_contact(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    """„Automatisch“: empfohlene Anbieter, Gewichtung nach Genauigkeit, keine weitere Frage."""
    mock_open_meteo(aioclient_mock)
    hass.config.country = "DE"
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {})
    r = await hass.config_entries.flow.async_configure(
        r["flow_id"], {CONF_NAME: "Auto", "location": {CONF_LATITUDE: 3.0, CONF_LONGITUDE: 4.0}, CONF_ELEVATION: 10}
    )
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"provider_mode": "auto"})
    assert r["step_id"] == "station"  # Anbieter-Schritt wird übersprungen
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"device": "__none__"})
    assert r["type"] == "create_entry"
    assert r["data"][CONF_PROVIDERS] == ["open_meteo_icon", "open_meteo_ecmwf", "bright_sky"]
    assert r["data"]["weighting"] == "auto" and r["data"][CONF_CONTACT] == ""


async def test_config_flow_welcome_and_steps_have_texts():
    """Jeder Schritt hat Titel und Beschreibung in beiden Sprachen."""
    import json
    from pathlib import Path
    base = Path(__file__).resolve().parents[1] / "custom_components" / "weather_fusion"
    for f in ("strings.json", "translations/de.json", "translations/en.json"):
        d = json.loads((base / f).read_text(encoding="utf-8"))
        for step in ("user", "location", "provider_mode", "providers", "station", "station_map"):
            assert d["config"]["step"][step]["title"], (f, step)
        for step in ("user", "location", "provider_mode", "providers"):
            assert d["config"]["step"][step]["description"], (f, step)
        assert {"auto", "custom"} <= set(d["selector"]["provider_mode_choice"]["options"]), f


async def test_options_flow_changes_are_applied(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    entry = make_entry()
    await setup(hass, entry)
    r = await hass.config_entries.options.async_init(entry.entry_id)
    assert r["type"] == "menu"
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"next_step_id": "plausibility"})
    r = await hass.config_entries.options.async_configure(r["flow_id"], {
        "dev_temperature": 1.0, "dev_humidity": 45.0, "dev_pressure": 12.0,
        "max_age_temperature_min": 180.0, "max_age_wind_min": 30.0,
    })
    assert r["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.options["dev_temperature"] == 1.0
    # Strenge Grenze (1 K) -> 7 °C Station gegen ~5,2 °C Anbieter wird jetzt verworfen, Reload hat stattgefunden
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.attributes["sources"]["temperature"] == "forecast"

    r = await hass.config_entries.options.async_init(entry.entry_id)
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"next_step_id": "providers"})
    r = await hass.config_entries.options.async_configure(r["flow_id"], {
        "providers": ["open_meteo_icon"], "provider_interval": 30, "weighting": "best",
    })
    assert r["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.options["providers"] == ["open_meteo_icon"]
    assert hass.states.get("sensor.wetterstation_bebra_active_providers").state == "1"


# ------------------------------------------------------------------ Version 0.2
async def test_online_entity_new_values_and_sensors(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    hass.states.async_set("sensor.ws90_uv_index", "2.5", {"unit_of_measurement": "UV index"})
    entry = make_entry(**{CONF_STATION: {**STATION, "uv_index": "sensor.ws90_uv_index"}})
    await setup(hass, entry)

    main = hass.states.get("weather.wetterstation_bebra")
    online = hass.states.get("weather.wetterstation_bebra_online_forecast")
    assert main is not None and online is not None
    # Karte findet die Online-Entität über wf_entry + source_mode
    assert main.attributes["wf_entry"] == online.attributes["wf_entry"] == entry.entry_id
    assert main.attributes["source_mode"] == "fusion" and online.attributes["source_mode"] == "online"

    # Hauptentität: Stationswert, Online: reines Anbieter-Mittel (ohne Abgleich)
    assert float(main.attributes["temperature"]) == 7.0
    assert float(online.attributes["temperature"]) == pytest.approx(5.2, abs=0.1)
    assert "dew_point" in main.attributes and "apparent_temperature" in main.attributes
    assert main.attributes["uv_index"] is not None  # (Station oder Schätzung, je nach Tageszeit)
    # Astronomie und Verlauf
    assert datetime.fromisoformat(main.attributes["sunrise"]) < datetime.fromisoformat(main.attributes["sunset"])
    assert main.attributes["moon_phase"]
    hist = main.attributes["station_history"]
    assert hist and hist[-1]["temperature"] == 7.0

    # Neue Sensoren
    assert hass.states.get("sensor.wetterstation_bebra_uv_index").state == "2.5"
    assert float(hass.states.get("sensor.wetterstation_bebra_dew_point").state) == pytest.approx(4.7, abs=0.2)
    assert hass.states.get("sensor.wetterstation_bebra_sunrise").state not in ("unknown", "unavailable")
    assert hass.states.get("sensor.wetterstation_bebra_sunset").state not in ("unknown", "unavailable")

    # Standard-Vorhersagedienst liefert für beide Entitäten UV, Taupunkt, gefühlte Temperatur
    for eid in ("weather.wetterstation_bebra", "weather.wetterstation_bebra_online_forecast"):
        resp = await hass.services.async_call(
            "weather", "get_forecasts", {"entity_id": eid, "type": "hourly"}, blocking=True, return_response=True
        )
        first = resp[eid]["forecast"][0]
        assert "dew_point" in first and "apparent_temperature" in first and "uv_index" in first
    fc_main = (await hass.services.async_call(
        "weather", "get_forecasts", {"entity_id": "weather.wetterstation_bebra", "type": "hourly"},
        blocking=True, return_response=True))["weather.wetterstation_bebra"]["forecast"]
    fc_on = (await hass.services.async_call(
        "weather", "get_forecasts", {"entity_id": "weather.wetterstation_bebra_online_forecast", "type": "hourly"},
        blocking=True, return_response=True))["weather.wetterstation_bebra_online_forecast"]["forecast"]
    assert fc_main[1]["temperature"] > fc_on[1]["temperature"] + 1.0

    # PV-Dienst enthält neue Felder
    out = await hass.services.async_call(
        DOMAIN, "get_forecast", {"type": "hourly", "hours": 6}, blocking=True, return_response=True
    )
    row = out["forecast"][0]
    assert {"uv_index", "dew_point_c", "apparent_temperature_c", "visibility_km"} <= set(row)


async def test_upgrade_from_old_store_without_new_fields(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, hass_storage):
    """Gespeicherte Anbieterdaten aus 0.1.0 (ohne UV/Sicht) dürfen den Start nicht stören."""
    mock_open_meteo(aioclient_mock, fail=True)  # offline: nur der Speicher steht zur Verfügung
    set_station(hass)
    entry = make_entry()
    old_points = [
        [(NOW - timedelta(hours=12) + timedelta(hours=i)).replace(minute=0, second=0).isoformat(),
         5.0, 80.0, 993.0, 10.0, 20.0, 200.0, 70.0, 0.0, None, 100.0, "cloudy"]
        for i in range(120)
    ]
    hass_storage[f"{DOMAIN}.{entry.entry_id}"] = {
        "version": 1, "minor_version": 1, "key": f"{DOMAIN}.{entry.entry_id}",
        "data": {"state": {}, "providers": {
            "open_meteo_icon": {"fetched_at": (NOW - timedelta(minutes=30)).isoformat(), "points": old_points}},
            "rain_hist": []},
    }
    await setup(hass, entry)
    main = hass.states.get("weather.wetterstation_bebra")
    assert main is not None and main.state != "unavailable"
    assert main.attributes["quality"] in ("degraded", "full")


# ------------------------------------------- Regen nur über Zähler erkennen (0.2.1)
def _rain_station():
    return {**STATION, "rain_total": "sensor.ws90_rain"}


async def test_rain_detected_from_counter_without_rate_sensor(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer):
    mock_open_meteo(aioclient_mock)  # Anbieter melden „bewölkt“ (weather_code 3), ohne Niederschlag
    set_station(hass)
    hass.states.async_set("sensor.ws90_rain", "100.0", {"unit_of_measurement": "mm"})
    await setup(hass, make_entry(**{CONF_STATION: _rain_station()}))
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.state == "cloudy" and st.attributes["rain_rate"] is None

    # 20 min später: Zähler +0,4 mm -> es regnet
    freezer.move_to(NOW + timedelta(minutes=20))
    hass.states.async_set("sensor.ws90_rain", "100.4", {"unit_of_measurement": "mm"})
    await hass.async_block_till_done()
    async_fire_time_changed(hass, NOW + timedelta(minutes=20, seconds=150))
    await hass.async_block_till_done()
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.state == "rainy"
    assert st.attributes["sources"]["condition"] == "station"
    assert st.attributes["rain_rate"] == pytest.approx(1.2, abs=0.05)


async def test_counter_unchanged_keeps_forecast_condition(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    hass.states.async_set("sensor.ws90_rain", "100.0", {"unit_of_measurement": "mm"})
    await setup(hass, make_entry(**{CONF_STATION: _rain_station()}))
    freezer.move_to(NOW + timedelta(minutes=20))
    hass.states.async_set("sensor.ws90_temperature", "7.5", {"unit_of_measurement": "°C"})  # irgendein Auslöser
    await hass.async_block_till_done()
    async_fire_time_changed(hass, NOW + timedelta(minutes=20, seconds=150))
    await hass.async_block_till_done()
    st = hass.states.get("weather.wetterstation_bebra")
    assert float(st.attributes["temperature"]) == 7.5
    assert st.state == "cloudy" and st.attributes["rain_rate"] is None  # „trocken“ wird nicht behauptet


async def test_rate_sensor_zero_but_counter_rising_counts_as_rain(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    hass.states.async_set("sensor.ws90_rain", "100.0", {"unit_of_measurement": "mm"})
    hass.states.async_set("sensor.ws90_rain_rate", "0", {"unit_of_measurement": "mm/h", "device_class": "precipitation_intensity"})
    station = {**_rain_station(), "rain_rate": "sensor.ws90_rain_rate"}
    await setup(hass, make_entry(**{CONF_STATION: station}))
    freezer.move_to(NOW + timedelta(minutes=20))
    hass.states.async_set("sensor.ws90_rain", "100.4", {"unit_of_measurement": "mm"})  # Rate steht zwischen den Kippungen auf 0
    await hass.async_block_till_done()
    async_fire_time_changed(hass, NOW + timedelta(minutes=20, seconds=150))
    await hass.async_block_till_done()
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.state == "rainy" and st.attributes["sources"]["condition"] == "station"


async def test_non_counter_source_does_not_fake_rain(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer):
    """Eine Stunden-/Minutensumme (setzt dauernd zurück) darf keine Regenrate und keinen 24-h-Wert erzeugen."""
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    hass.states.async_set("sensor.ws90_rain", "100.0", {"unit_of_measurement": "mm"})
    entry = make_entry(**{CONF_STATION: _rain_station()})
    await setup(hass, entry)
    coord = entry.runtime_data
    # die Quelle hat in den letzten 24 h schon mehrfach zurückgesetzt -> kein Zähler
    coord._rain_resets = [NOW - timedelta(minutes=10 * i) for i in range(1, 6)]
    freezer.move_to(NOW + timedelta(minutes=20))
    hass.states.async_set("sensor.ws90_rain", "100.4", {"unit_of_measurement": "mm"})
    await hass.async_block_till_done()
    async_fire_time_changed(hass, NOW + timedelta(minutes=20, seconds=150))
    await hass.async_block_till_done()
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.state == "cloudy" and st.attributes["rain_rate"] is None


async def test_binary_rain_sensor_drives_condition(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    hass.states.async_set("binary_sensor.ws90_rain", "on")
    await setup(hass, make_entry(**{CONF_STATION: {**STATION, "rain_detected": "binary_sensor.ws90_rain"}}))
    st = hass.states.get("weather.wetterstation_bebra")
    assert st.state == "rainy" and st.attributes["sources"]["condition"] == "station"


async def test_station_inputs_sensor_and_diagnostics(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker):
    mock_open_meteo(aioclient_mock)
    set_station(hass)
    entry = make_entry()
    await setup(hass, entry)
    st = hass.states.get("sensor.wetterstation_bebra_station_inputs")
    assert st is not None and st.state == "5/5"
    inp = st.attributes["inputs"]
    assert inp["temperature"]["entity"] == "sensor.ws90_temperature" and inp["temperature"]["status"] == "ok"
    assert st.attributes["condition_source"] == "forecast"

    from custom_components.weather_fusion.diagnostics import async_get_config_entry_diagnostics

    diag = await async_get_config_entry_diagnostics(hass, entry)
    assert diag["config"][CONF_LATITUDE] == "**REDACTED**"
    assert diag["station_inputs"]["humidity"]["used"] == 85.0
    assert diag["result"]["quality"] == "full"
