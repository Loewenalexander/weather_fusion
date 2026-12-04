"""Weather Fusion – Wetterstation und Vorhersageanbieter zu einer realistischen Prognose verbinden."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import CARD_URL, DOMAIN, SERVICE_GET_FORECAST, VERSION
from .config_flow import RELOAD_BY_FLOW
from .coordinator import WeatherFusionCoordinator

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.WEATHER, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

SERVICE_SCHEMA = vol.Schema(
    {
        vol.Optional("config_entry"): cv.string,
        vol.Optional("type", default="hourly"): vol.In(["hourly", "daily"]),
        vol.Optional("hours", default=48): vol.All(vol.Coerce(int), vol.Range(min=1, max=168)),
    }
)


def _round(v: float | None, n: int = 1) -> float | None:
    return None if v is None else round(v, n)


async def _register_card(hass: HomeAssistant) -> None:
    """Dashboard-Karte ausliefern. Darf die Integration nie am Start hindern.

    Die Imports stehen absichtlich hier drin: Ändert eine neue HA-Version diese
    Schnittstellen, fehlt nur die Karte – Wetter und Sensoren laufen weiter.
    """
    try:
        from homeassistant.components.frontend import add_extra_js_url
        from homeassistant.components.http import StaticPathConfig

        card = Path(__file__).parent / "www" / "weather-fusion-card.js"
        if getattr(hass, "http", None) is None:
            _LOGGER.warning("HTTP-Server nicht verfügbar, die Weather-Fusion-Karte wird nicht geladen")
            return
        await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), False)])
        add_extra_js_url(hass, f"{CARD_URL}?v={VERSION}")
    except Exception as err:  # noqa: BLE001 - Karte ist optional
        _LOGGER.warning("Weather-Fusion-Karte konnte nicht registriert werden: %s", err)


def _loaded_entries(hass: HomeAssistant) -> list[ConfigEntry]:
    getter = getattr(hass.config_entries, "async_loaded_entries", None)
    if getter is not None:
        return list(getter(DOMAIN))
    return [e for e in hass.config_entries.async_entries(DOMAIN) if e.state.value == "loaded"]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karte ausliefern und Dienst registrieren (einmalig)."""
    await _register_card(hass)

    async def handle_get_forecast(call: ServiceCall) -> ServiceResponse:
        entries = _loaded_entries(hass)
        wanted = call.data.get("config_entry")
        if wanted:
            entries = [e for e in entries if e.entry_id == wanted]
        if not entries:
            raise ServiceValidationError("Keine geladene Weather-Fusion-Instanz gefunden")
        coord: WeatherFusionCoordinator = entries[0].runtime_data
        d = coord.data
        if d is None:
            raise ServiceValidationError("Noch keine Daten berechnet")
        if call.data["type"] == "daily":
            items: list[dict[str, Any]] = [
                {
                    "datetime": x["datetime"], "date": x["local_date"],
                    "temperature_c": _round(x["temperature"]), "templow_c": _round(x["templow"]),
                    "precipitation_mm": _round(x["precipitation"]),
                    "precipitation_probability": _round(x["precip_prob"], 0),
                    "wind_speed_kmh": _round(x["wind_speed"]), "wind_gust_kmh": _round(x["wind_gust"]),
                    "cloud_cover_pct": _round(x["cloud_cover"], 0), "condition": x["condition"],
                    "ghi_kwh_m2": _round(x["ghi_kwh_m2"], 2),
                }
                for x in d.daily
            ][: max(1, call.data["hours"] // 24)]
        else:
            items = [
                {
                    "datetime": h.time.isoformat(),
                    "temperature_c": _round(h.temperature), "humidity_pct": _round(h.humidity, 0),
                    "pressure_hpa": _round(h.pressure), "wind_speed_kmh": _round(h.wind_speed),
                    "wind_gust_kmh": _round(h.wind_gust), "wind_bearing_deg": _round(h.wind_bearing, 0),
                    "cloud_cover_pct": _round(h.cloud_cover, 0),
                    "precipitation_mm": _round(h.precipitation, 2),
                    "precipitation_probability": _round(h.precip_prob, 0),
                    "ghi_wm2": _round(h.radiation, 0), "condition": h.condition,
                    "temperature_spread_k": _round(h.spread_temperature),
                }
                for h in d.hourly[: call.data["hours"]]
            ]
        return {
            "quality": d.quality,
            "best_provider": d.best_provider,
            "providers_used": d.used_providers,
            "forecast": items,
        }

    hass.services.async_register(
        DOMAIN, SERVICE_GET_FORECAST, handle_get_forecast,
        schema=SERVICE_SCHEMA, supports_response=SupportsResponse.ONLY,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = WeatherFusionCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    if not RELOAD_BY_FLOW:  # ältere/andere HA-Versionen: selbst neu laden, wenn Optionen geändert werden
        entry.async_on_unload(entry.add_update_listener(_reload_on_change))
    return True


async def _reload_on_change(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok and getattr(entry, "runtime_data", None) is not None:
        try:
            await entry.runtime_data.async_flush()
        except Exception as err:  # noqa: BLE001 - Speichern darf das Entladen nicht kippen
            _LOGGER.warning("Lernzustand konnte nicht gespeichert werden: %s", err)
    return ok
