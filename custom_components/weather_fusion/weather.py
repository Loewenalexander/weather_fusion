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

from homeassistant.util import dt as dt_util

from .const import DOMAIN, VERSION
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
    async_add_entities(
        [WeatherFusionWeather(entry.runtime_data, entry), WeatherFusionOnlineWeather(entry.runtime_data, entry)]
    )


class WeatherFusionWeather(CoordinatorEntity[WeatherFusionCoordinator], WeatherEntity):
    """Fusionierte Wetterdaten (Station + Anbieter)."""

    _attr_has_entity_name = True
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_native_pressure_unit = UnitOfPressure.HPA
    _attr_native_wind_speed_unit = UnitOfSpeed.KILOMETERS_PER_HOUR
    _attr_native_precipitation_unit = UnitOfLength.MILLIMETERS
    _attr_native_visibility_unit = UnitOfLength.KILOMETERS
    # Grosse Listen nicht in die Langzeitdatenbank schreiben
    _unrecorded_attributes = frozenset({"station_history", "sources", "providers_used"})
    online = False  # True in der Unterklasse: Anbieter-Mittel ohne Stationsabgleich
    _attr_supported_features = (
        WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY
    )

    def __init__(self, coordinator: WeatherFusionCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_weather"
        if not self.online:
            self._attr_name = None  # Hauptentität trägt den Gerätenamen; die Online-Entität den übersetzten Namen
        self._attr_device_info = device_info(entry)

    @property
    def _cur(self) -> dict[str, Any]:
        d = self.coordinator.data
        if not d:
            return {}
        return d.online_current if self.online else d.current

    @property
    def _hours(self) -> list[FusedHour]:
        d = self.coordinator.data
        return [] if not d else (d.online_hourly if self.online else d.hourly)

    @property
    def _days(self) -> list[dict[str, Any]]:
        d = self.coordinator.data
        return [] if not d else (d.online_daily if self.online else d.daily)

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
    def uv_index(self) -> float | None:
        return _r(self._cur.get("uv_index"), 1)

    @property
    def native_visibility(self) -> float | None:
        return _r(self._cur.get("visibility"), 1)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self.coordinator.data
        if not d:
            return {}
        # `wf_entry` + `source_mode` erlauben der Karte, die Online-Entität zur Hauptentität zu finden
        entry_id = self.coordinator.config_entry.entry_id
        if self.online:
            return {"wf_entry": entry_id, "source_mode": "online", "providers_used": d.used_providers}
        cur = d.current
        sun = d.astro or {}
        return {
            "wf_entry": entry_id,
            "source_mode": "fusion",
            "quality": d.quality,
            "sources": d.current_source,
            "providers_used": d.used_providers,
            "best_provider": d.best_provider,
            "rain_last_24h": _r(cur.get("rain_24h"), 1),
            "rain_rate": _r(cur.get("rain_rate"), 1),
            "irradiance": _r(cur.get("radiation"), 0),
            "sunrise": sun["sunrise"].isoformat() if sun.get("sunrise") else None,
            "sunset": sun["sunset"].isoformat() if sun.get("sunset") else None,
            "daylight_hours": _r(sun.get("daylight_h"), 2),
            "moon_phase": sun.get("moon_name"),
            "moon_phase_fraction": _r(sun.get("moon_phase"), 3),
            "station_history": self.coordinator.history.to_list(dt_util.utcnow(), 24),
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
        fc["native_dew_point"] = _r(h.dew_point)
        fc["native_apparent_temperature"] = _r(h.apparent_temperature)
        fc["uv_index"] = _r(h.uv_index, 1)
        return fc

    async def async_forecast_hourly(self) -> list[Forecast] | None:
        hours = self._hours
        if not hours:
            return None
        return [self._hour_fc(h) for h in hours[:96]]

    async def async_forecast_daily(self) -> list[Forecast] | None:
        days = self._days
        if not days:
            return None
        out: list[Forecast] = []
        for x in days:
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
            fc["uv_index"] = _r(x.get("uv_index"), 1)
            fc["native_apparent_temperature"] = _r(x.get("apparent_temperature"))
            fc["native_dew_point"] = _r(x.get("dew_point"))
            out.append(fc)
        return out

    @callback
    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self.hass.async_create_task(self.async_update_listeners(("daily", "hourly")))


class WeatherFusionOnlineWeather(WeatherFusionWeather):
    """Reine Online-Prognose: Mittel der Anbieter OHNE Abgleich mit der eigenen Station.

    Dient der Darstellung "Online-Prognose" bzw. dem Vergleich in der Karte.
    """

    online = True
    _attr_translation_key = "online"

    def __init__(self, coordinator: WeatherFusionCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_weather_online"
