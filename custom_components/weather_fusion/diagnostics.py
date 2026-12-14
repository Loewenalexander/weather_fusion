"""Diagnose-Download (Einstellungen -> Geräte & Dienste -> Weather Fusion -> Diagnose herunterladen)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import VERSION
from .sensor import station_inputs

TO_REDACT = {"latitude", "longitude", "contact", "elevation"}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    coordinator = entry.runtime_data
    d = coordinator.data
    return {
        "version": VERSION,
        "config": async_redact_data({**entry.data, **entry.options}, TO_REDACT),
        "station_inputs": station_inputs(coordinator),
        "result": None
        if d is None
        else {
            "quality": d.quality,
            "station_flags": d.station_flags,
            "pressure_mode": d.pressure_mode,
            "current": {k: v for k, v in d.current.items() if k not in ("sunrise", "sunset")},
            "current_source": d.current_source,
            "used_providers": d.used_providers,
            "deltas": d.deltas,
            "rain_ratio": d.rain_ratio,
        },
        "provider_errors": dict(coordinator.provider_errors),
    }
