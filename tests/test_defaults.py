"""Eigener Karten-Standard (Websocket + Speicher)."""
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from unittest.mock import patch

from custom_components.weather_fusion.card_defaults import CardDefaults, clean_defaults
from custom_components.weather_fusion.const import DOMAIN


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    with patch("custom_components.weather_fusion.add_extra_js_url"), patch(
        "homeassistant.components.http.HomeAssistantHTTP.async_register_static_paths", create=True
    ):
        yield


async def _setup(hass):
    from homeassistant.setup import async_setup_component
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()


def test_clean_defaults_drops_card_specific_keys_and_rejects_junk():
    out = clean_defaults({"type": "custom:x", "entity": "weather.a", "irradiance_entity": "sensor.b", "pack": "flat", "layout": "tiles"})
    assert out == {"pack": "flat", "layout": "tiles"}
    with pytest.raises(ValueError):
        clean_defaults("kein objekt")
    with pytest.raises(ValueError):
        clean_defaults({"x": "a" * 40000})
    with pytest.raises(ValueError):
        clean_defaults({"x": {1, 2}})  # nicht JSON-fähig


async def test_ws_set_get_clear_roundtrip(hass, hass_ws_client):
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "weather_fusion/defaults_get"})
    assert (await client.receive_json())["result"] == {"config": None}

    await client.send_json({"id": 2, "type": "weather_fusion/defaults_set", "config": {"pack": "line", "scheme": "dark", "entity": "weather.zz"}})
    r = await client.receive_json()
    assert r["success"] and r["result"]["config"] == {"pack": "line", "scheme": "dark"}

    await client.send_json({"id": 3, "type": "weather_fusion/defaults_get"})
    assert (await client.receive_json())["result"]["config"] == {"pack": "line", "scheme": "dark"}

    await client.send_json({"id": 4, "type": "weather_fusion/defaults_set", "config": None})
    assert (await client.receive_json())["result"] == {"config": None}
    await client.send_json({"id": 5, "type": "weather_fusion/defaults_get"})
    assert (await client.receive_json())["result"] == {"config": None}


async def test_ws_set_rejects_too_large_and_non_admin(hass, hass_ws_client, hass_read_only_access_token):
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "weather_fusion/defaults_set", "config": {"x": "a" * 40000}})
    r = await client.receive_json()
    assert not r["success"] and r["error"]["code"] == "invalid_format"

    ro = await hass_ws_client(hass, hass_read_only_access_token)
    await ro.send_json({"id": 1, "type": "weather_fusion/defaults_set", "config": {"pack": "flat"}})
    r = await ro.receive_json()
    assert not r["success"] and r["error"]["code"] == "unauthorized"
    # lesen darf jeder angemeldete Nutzer
    await ro.send_json({"id": 2, "type": "weather_fusion/defaults_get"})
    assert (await ro.receive_json())["success"]


async def test_defaults_survive_restart_of_store(hass):
    d = CardDefaults(hass)
    await d.async_set({"pack": "glyph"})
    d2 = CardDefaults(hass)  # frisch geladen, liest aus dem Speicher
    assert await d2.async_get() == {"pack": "glyph"}
