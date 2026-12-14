"""Weather Fusion – Wetterstation und Vorhersageanbieter zu einer realistischen Prognose verbinden."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .card_defaults import async_register_commands
from .const import CARD_URL, DOMAIN, SERVICE_GET_FORECAST, VERSION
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


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karte ausliefern und Dienst registrieren (einmalig)."""
    card = Path(__file__).parent / "www" / "weather-fusion-card.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(card), False)])
    add_extra_js_url(hass, f"{CARD_URL}?v={VERSION}")
    async_register_commands(hass)

    async def handle_get_forecast(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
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
                    "uv_index_max": _round(x.get("uv_index"), 1),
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
                    "uv_index": _round(h.uv_index, 1), "dew_point_c": _round(h.dew_point),
                    "apparent_temperature_c": _round(h.apparent_temperature),
                    "visibility_km": _round(h.visibility, 1),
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
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.async_flush()
    return ok
