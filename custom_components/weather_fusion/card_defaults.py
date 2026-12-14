"""Eigener Karten-Standard: serverseitig gespeichert, damit er auf jedem Gerät und Browser gilt."""
from __future__ import annotations

import json
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import DOMAIN

STORE_KEY = f"{DOMAIN}.card_defaults"
STORE_VERSION = 1
DATA_KEY = f"{DOMAIN}_card_defaults"
MAX_BYTES = 30000
# Diese Schlüssel gehören zur einzelnen Karte, nicht zum Standard
DROP_KEYS = {"type", "entity", "irradiance_entity"}


def clean_defaults(cfg: Any) -> dict[str, Any]:
    """Prüft und bereinigt einen Karten-Standard. Wirft ValueError bei ungültigen Daten."""
    if not isinstance(cfg, dict):
        raise ValueError("Der Standard muss ein Objekt sein")
    out = {str(k): v for k, v in cfg.items() if str(k) not in DROP_KEYS}
    try:
        size = len(json.dumps(out, ensure_ascii=False))
    except (TypeError, ValueError) as err:
        raise ValueError("Der Standard enthält ungültige Werte") from err
    if size > MAX_BYTES:
        raise ValueError("Der Standard ist zu groß")
    return out


class CardDefaults:
    """Lädt und speichert den Standard (ein Satz für die ganze Home-Assistant-Instanz)."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORE_VERSION, STORE_KEY)
        self._config: dict[str, Any] | None = None
        self._loaded = False

    async def async_get(self) -> dict[str, Any] | None:
        if not self._loaded:
            data = await self._store.async_load()
            cfg = (data or {}).get("config")
            try:
                self._config = clean_defaults(cfg) if cfg else None
            except ValueError:
                self._config = None
            self._loaded = True
        return self._config

    async def async_set(self, cfg: dict[str, Any] | None) -> dict[str, Any] | None:
        self._config = clean_defaults(cfg) if cfg else None
        self._loaded = True
        await self._store.async_save({"config": self._config})
        return self._config


def _defaults(hass: HomeAssistant) -> CardDefaults:
    store = hass.data.get(DATA_KEY)
    if store is None:
        store = hass.data[DATA_KEY] = CardDefaults(hass)
    return store


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/defaults_get"})
@websocket_api.async_response
async def ws_defaults_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    connection.send_result(msg["id"], {"config": await _defaults(hass).async_get()})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/defaults_set", vol.Required("config"): vol.Any(None, dict)}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_defaults_set(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        saved = await _defaults(hass).async_set(msg["config"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_format", str(err))
        return
    connection.send_result(msg["id"], {"config": saved})


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_defaults_get)
    websocket_api.async_register_command(hass, ws_defaults_set)
