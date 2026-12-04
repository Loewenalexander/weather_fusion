"""Wetter-Entität mit fusionierter Vorhersage."""
from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.weather import (
    Forecast,
    WeatherEntity,
    WeatherEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPressure, UnitOfSpeed, UnitOfTemperature, UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_FORECAST_HOURS, DEFAULT_FORECAST_HOURS, DOMAIN, VERSION
from .coordinator import WeatherFusionCoordinator
from .fusion.models import FusedHour


def device_info(entry: ConfigEntry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Weather Fusion",
        model="Station + Prognose",
        sw_version=VERSION,
    )


def _r(v: float | None, n: int = 1) -> float | None:
    return None if v is None else round(v, n)


def _int(v: float | None) -> int | None:
    return None if v is None else int(round(v))


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([WeatherFusionWeather(entry.runtime_data, entry)])


class WeatherFusionWeather(CoordinatorEntity[WeatherFusionCoordinator], WeatherEntity):
    """Fusionierte Wetterdaten (Station + Anbieter)."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_pressure_unit = UnitOfPressure.HPA
    _attr_native_wind_speed_unit = UnitOfSpeed.KILOMETERS_PER_HOUR
    _attr_native_precipitation_unit = UnitOfLength.MILLIMETERS
    _attr_supported_features = (
        WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY
    )

    def __init__(self, coordinator: WeatherFusionCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_weather"
        self._attr_device_info = device_info(entry)

    @property
    def _cur(self) -> dict[str, Any]:
        return self.coordinator.data.current if self.coordinator.data else {}

    @property
    def available(self) -> bool:
        return bool(self._cur)

    @property
    def condition(self) -> str | None:
        return self._cur.get("condition")

    @property
    def native_temperature(self) -> float | None:
        return _r(self._cur.get("temperature"))

    @property
    def native_apparent_temperature(self) -> float | None:
        return _r(self._cur.get("apparent_temperature"))

    @property
    def native_dew_point(self) -> float | None:
        return _r(self._cur.get("dew_point"))

    @property
    def humidity(self) -> float | None:
        return _r(self._cur.get("humidity"), 0)

    @property
    def native_pressure(self) -> float | None:
        return _r(self._cur.get("pressure"))

    @property
    def native_wind_speed(self) -> float | None:
        return _r(self._cur.get("wind_speed"))

    @property
    def native_wind_gust_speed(self) -> float | None:
        return _r(self._cur.get("wind_gust"))

    @property
    def wind_bearing(self) -> float | None:
        return _r(self._cur.get("wind_bearing"), 0)

    @property
    def cloud_coverage(self) -> float | None:
        return _r(self._cur.get("cloud_cover"), 0)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self.coordinator.data
        if not d:
            return {}
        return {
            "quality": d.quality,
            "sources": d.current_source,
            "providers_used": d.used_providers,
            "best_provider": d.best_provider,
        }

    # ------------------------------------------------------------- Vorhersagen
    @staticmethod
    def _hour_fc(h: FusedHour) -> Forecast:
        fc: Forecast = {"datetime": h.time.isoformat()}
        fc["condition"] = h.condition
        fc["native_temperature"] = _r(h.temperature)
        fc["native_precipitation"] = _r(h.precipitation, 2)
        fc["precipitation_probability"] = _int(h.precip_prob)
        fc["native_pressure"] = _r(h.pressure)
        fc["native_wind_speed"] = _r(h.wind_speed)
        fc["native_wind_gust_speed"] = _r(h.wind_gust)
        fc["wind_bearing"] = _r(h.wind_bearing, 0)
        fc["humidity"] = _r(h.humidity, 0)
        fc["cloud_coverage"] = _int(h.cloud_cover)
        return fc

    async def async_forecast_hourly(self) -> list[Forecast] | None:
        d = self.coordinator.data
        if not d or not d.hourly:
            return None
        try:
            n = int(self.coordinator.conf.get(CONF_FORECAST_HOURS, DEFAULT_FORECAST_HOURS))
        except (TypeError, ValueError):
            n = DEFAULT_FORECAST_HOURS
        return [self._hour_fc(h) for h in d.hourly[:n]]

    async def async_forecast_daily(self) -> list[Forecast] | None:
        d = self.coordinator.data
        if not d or not d.daily:
            return None
        out: list[Forecast] = []
        for x in d.daily:
            fc: Forecast = {"datetime": x["datetime"]}
            fc["condition"] = x["condition"]
            fc["native_temperature"] = _r(x["temperature"])
            fc["native_templow"] = _r(x["templow"])
            fc["native_precipitation"] = _r(x["precipitation"], 1)
            fc["precipitation_probability"] = _int(x["precip_prob"])
            fc["native_wind_speed"] = _r(x["wind_speed"])
            fc["native_wind_gust_speed"] = _r(x["wind_gust"])
            fc["wind_bearing"] = _r(x["wind_bearing"], 0)
            fc["humidity"] = _r(x["humidity"], 0)
            fc["native_pressure"] = _r(x["pressure"])
            fc["cloud_coverage"] = _int(x["cloud_cover"])
            out.append(fc)
        return out

    @callback
    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self.hass.async_create_task(self.async_update_listeners(("daily", "hourly")))
