"""Diagnose- und PV-Sensoren (Schnittstelle zu Solar-/PV-Prognosen)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, PERCENTAGE, UnitOfLength, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .coordinator import WeatherFusionCoordinator
from .fusion.models import FusionResult
from .weather import device_info

KWH_M2 = "kWh/m²"
W_M2 = "W/m²"


def _ghi_day(d: FusionResult, offset: int, remaining: bool = False) -> float | None:
    day = (dt_util.now() + timedelta(days=offset)).date()
    now = dt_util.utcnow()
    vals = [
        h.radiation
        for h in d.hourly
        if h.radiation is not None
        and dt_util.as_local(h.time).date() == day
        and (not remaining or h.time + timedelta(hours=1) > now)
    ]
    return round(sum(vals) / 1000.0, 2) if vals else None


def _next(d: FusionResult, var: str, hours: int) -> float | None:
    vals = [getattr(h, var) for h in d.hourly[:hours] if getattr(h, var) is not None]
    return round(sum(vals), 1) if vals else None


@dataclass(frozen=True, kw_only=True)
class FusionSensorDescription(SensorEntityDescription):
    value_fn: Callable[[FusionResult], Any]


SENSORS: tuple[FusionSensorDescription, ...] = (
    FusionSensorDescription(
        key="quality",
        translation_key="quality",
        device_class=SensorDeviceClass.ENUM,
        options=["full", "degraded", "providers_only", "station_only", "unavailable"],
        value_fn=lambda d: d.quality,
    ),
    FusionSensorDescription(
        key="best_provider",
        translation_key="best_provider",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.best_provider,
    ),
    FusionSensorDescription(
        key="providers_active",
        translation_key="providers_active",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: len(d.used_providers),
    ),
    FusionSensorDescription(
        key="delta_temperature",
        translation_key="delta_temperature",
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="K",
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.deltas.get("temperature"),
    ),
    FusionSensorDescription(
        key="delta_humidity",
        translation_key="delta_humidity",
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.deltas.get("humidity"),
    ),
    FusionSensorDescription(
        key="delta_pressure",
        translation_key="delta_pressure",
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="hPa",
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.deltas.get("pressure"),
    ),
    FusionSensorDescription(
        key="delta_wind",
        translation_key="delta_wind",
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="km/h",
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.deltas.get("wind_speed"),
    ),
    FusionSensorDescription(
        key="rain_ratio",
        translation_key="rain_ratio",
        entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=2,
        value_fn=lambda d: round(d.rain_ratio, 2),
    ),
    FusionSensorDescription(
        key="precipitation_24h",
        translation_key="precipitation_24h",
        native_unit_of_measurement=UnitOfLength.MILLIMETERS,
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _next(d, "precipitation", 24),
    ),
    FusionSensorDescription(
        key="irradiance_now",
        translation_key="irradiance_now",
        native_unit_of_measurement=W_M2,
        device_class=SensorDeviceClass.IRRADIANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda d: None if d.current.get("radiation") is None else round(d.current["radiation"]),
    ),
    FusionSensorDescription(
        key="irradiance_next_hour",
        translation_key="irradiance_next_hour",
        native_unit_of_measurement=W_M2,
        device_class=SensorDeviceClass.IRRADIANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda d: None if len(d.hourly) < 2 or d.hourly[1].radiation is None else round(d.hourly[1].radiation),
    ),
    FusionSensorDescription(
        key="irradiation_today_remaining",
        translation_key="irradiation_today_remaining",
        native_unit_of_measurement=KWH_M2,
        suggested_display_precision=2,
        value_fn=lambda d: _ghi_day(d, 0, remaining=True),
    ),
    FusionSensorDescription(
        key="irradiation_today",
        translation_key="irradiation_today",
        native_unit_of_measurement=KWH_M2,
        suggested_display_precision=2,
        value_fn=lambda d: _ghi_day(d, 0),
    ),
    FusionSensorDescription(
        key="irradiation_tomorrow",
        translation_key="irradiation_tomorrow",
        native_unit_of_measurement=KWH_M2,
        suggested_display_precision=2,
        value_fn=lambda d: _ghi_day(d, 1),
    ),
    FusionSensorDescription(
        key="uv_index",
        translation_key="uv_index",
        native_unit_of_measurement="UV index",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: None if d.current.get("uv_index") is None else round(d.current["uv_index"], 1),
    ),
    FusionSensorDescription(
        key="dew_point",
        translation_key="dew_point",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: None if d.current.get("dew_point") is None else round(d.current["dew_point"], 1),
    ),
    FusionSensorDescription(
        key="apparent_temperature",
        translation_key="apparent_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: None if d.current.get("apparent_temperature") is None else round(d.current["apparent_temperature"], 1),
    ),
    FusionSensorDescription(
        key="visibility",
        translation_key="visibility",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: None if d.current.get("visibility") is None else round(d.current["visibility"], 1),
    ),
    FusionSensorDescription(
        key="sunrise",
        translation_key="sunrise",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: (d.astro or {}).get("sunrise"),
    ),
    FusionSensorDescription(
        key="sunset",
        translation_key="sunset",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: (d.astro or {}).get("sunset"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    coordinator: WeatherFusionCoordinator = entry.runtime_data
    async_add_entities([*(FusionSensor(coordinator, entry, d) for d in SENSORS), StationInputsSensor(coordinator, entry)])


def station_inputs(coordinator: WeatherFusionCoordinator) -> dict[str, dict[str, Any]]:
    """Welche Station-Sensoren sind zugeordnet, was liefern sie und was hat die Fusion daraus gemacht?"""
    d = coordinator.data
    flags = d.station_flags if d else {}
    used = d.station_now if d else {}
    out: dict[str, dict[str, Any]] = {}
    for var, eid in coordinator.station_entities.items():
        st = coordinator.hass.states.get(eid)
        used_v = used.get(var)
        out[var] = {
            "entity": eid,
            "state": st.state if st else "nicht vorhanden",
            "unit": st.attributes.get("unit_of_measurement") if st else None,
            "status": flags.get(var, "-"),
            "used": None if used_v is None else round(used_v, 2),
        }
    if d and "rain_rate" in used and "rain_rate" not in out:
        out["rain_rate"] = {"entity": "(aus Regenzähler abgeleitet)", "state": None, "unit": "mm/h", "status": "derived", "used": round(used["rain_rate"], 2)}
    return out


class StationInputsSensor(CoordinatorEntity[WeatherFusionCoordinator], SensorEntity):
    """Diagnose: zeigt, welche Stationswerte ankommen (hilft bei „warum zeigt es Regen/Wind nicht?“)."""

    _attr_has_entity_name = True
    _attr_translation_key = "station_inputs"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"inputs"})

    def __init__(self, coordinator: WeatherFusionCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_station_inputs"
        self._attr_device_info = device_info(entry)

    @property
    def native_value(self) -> str | None:
        if not self.coordinator.data:
            return None
        inp = station_inputs(self.coordinator)
        return f"{sum(1 for v in inp.values() if v['status'] in ('ok', 'derived'))}/{len(inp)}"

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        d = self.coordinator.data
        if not d:
            return None
        return {
            "inputs": station_inputs(self.coordinator),
            "condition_source": d.current_source.get("condition"),
            "condition": d.current.get("condition"),
        }


class FusionSensor(CoordinatorEntity[WeatherFusionCoordinator], SensorEntity):
    _attr_has_entity_name = True
    # Die Stundenliste ist gross – nicht in die Langzeitdatenbank schreiben
    _unrecorded_attributes = frozenset({"forecast", "daily", "errors", "weights"})
    entity_description: FusionSensorDescription

    def __init__(
        self, coordinator: WeatherFusionCoordinator, entry: ConfigEntry, desc: FusionSensorDescription
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = desc
        self._attr_unique_id = f"{entry.entry_id}_{desc.key}"
        self._attr_device_info = device_info(entry)

    @property
    def available(self) -> bool:
        d = self.coordinator.data
        return d is not None and (d.quality != "unavailable" or self.entity_description.key == "quality")

    @property
    def native_value(self) -> Any:
        d = self.coordinator.data
        return self.entity_description.value_fn(d) if d else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        d = self.coordinator.data
        key = self.entity_description.key
        if not d:
            return None
        if key == "irradiation_today":
            return {
                "forecast": [
                    {
                        "datetime": h.time.isoformat(),
                        "ghi_wm2": None if h.radiation is None else round(h.radiation),
                        "cloud_cover": None if h.cloud_cover is None else round(h.cloud_cover),
                        "temperature": None if h.temperature is None else round(h.temperature, 1),
                    }
                    for h in d.hourly[:72]
                ],
                "daily": [
                    {"date": x["local_date"], "ghi_kwh_m2": None if x["ghi_kwh_m2"] is None else round(x["ghi_kwh_m2"], 2)}
                    for x in d.daily
                ],
            }
        if key == "providers_active":
            return {
                "used": d.used_providers,
                "errors": dict(self.coordinator.provider_errors),
                "weights": {k: {n: round(w, 2) for n, w in v.items()} for k, v in d.provider_weights.items()},
            }
        if key == "quality":
            return {"station_flags": d.station_flags, "pressure_mode": d.pressure_mode}
        return None
