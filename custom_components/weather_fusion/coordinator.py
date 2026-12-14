"""Koordinator: holt Anbieterdaten, liest die Station, rechnet die Fusion."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_LATITUDE,
    CONF_LONGITUDE,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from . import api
from .const import (
    CONF_CONTACT,
    CONF_DEV_HUMIDITY,
    CONF_DEV_PRESSURE,
    CONF_DEV_TEMPERATURE,
    CONF_ELEVATION,
    CONF_INTERVAL,
    CONF_MAX_AGE_TEMP,
    CONF_MAX_AGE_WIND,
    CONF_PRESSURE_MODE,
    CONF_PROVIDERS,
    CONF_RAIN_CORRECTION,
    CONF_STATION,
    CONF_TAU_HUMIDITY,
    CONF_TAU_PRESSURE,
    CONF_TAU_TEMPERATURE,
    CONF_TAU_WIND,
    CONF_WEATHER_ENTITIES,
    CONF_WEIGHTING,
    DEFAULT_INTERVAL,
    DOMAIN,
    MIN_INTERVAL,
    PROVIDER_BRIGHT_SKY,
    PROVIDER_MET_NO,
    PROVIDER_WEATHER_ENTITY,
    REFRESH_COOLDOWN,
    STORE_VERSION,
    UPDATE_SECONDS,
)
from .fusion import rain as rainmod
from .fusion.history import StationHistory
from .fusion.engine import run_fusion
from .fusion.models import (
    FusionParams,
    FusionResult,
    FusionState,
    HourPoint,
    ProviderForecast,
    StationReading,
)
from .fusion.providers import OPEN_METEO_MODELS, parse_ha_forecast
from .fusion.serialize import provider_from_dict, provider_to_dict
from .fusion.units import pressure_to_hpa, precip_to_mm, temp_to_c, wind_to_kmh

_LOGGER = logging.getLogger(__name__)


def _unit_convert(var: str, value: float, unit: str | None) -> float:
    if var == "temperature":
        return temp_to_c(value, unit)
    if var == "pressure":
        return pressure_to_hpa(value, unit)
    if var in ("wind_speed", "wind_gust"):
        return wind_to_kmh(value, unit)
    if var == "rain_rate":
        return value * 25.4 if (unit or "").lower() in ("in/h", "in/hr") else value
    if var in ("rain_total", "rain_24h"):
        return precip_to_mm(value, unit)
    if var == "radiation" and (unit or "").lower().startswith("kw"):
        return value * 1000.0
    if var == "illuminance" and (unit or "").lower() in ("klx", "klux"):
        return value * 1000.0
    return value


class WeatherFusionCoordinator(DataUpdateCoordinator[FusionResult]):
    """Zentrale Datenquelle der Integration."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {entry.title}",
            update_interval=timedelta(seconds=UPDATE_SECONDS),
            request_refresh_debouncer=Debouncer(
                hass, _LOGGER, cooldown=REFRESH_COOLDOWN, immediate=False
            ),
        )
        self._store: Store[dict[str, Any]] = Store(
            hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}"
        )
        self.fusion_state = FusionState()
        self.providers: dict[str, ProviderForecast] = {}
        self.provider_errors: dict[str, str] = {}
        self.provider_last_ok: dict[str, datetime] = {}
        self._next_fetch: dict[str, datetime] = {}
        self._fail: dict[str, int] = {}
        self._last_modified: dict[str, str] = {}
        self._prev_ok: dict[str, tuple[float, datetime]] = {}
        self._rain_hist: list[tuple[datetime, float]] = []
        self._rain_resets: list[datetime] = []
        self.history = StationHistory()
        self._last_trigger = dt_util.utcnow() - timedelta(hours=1)

    # ------------------------------------------------------------ Konfiguration
    @property
    def conf(self) -> dict[str, Any]:
        return {**self.config_entry.data, **self.config_entry.options}

    @property
    def provider_keys(self) -> list[str]:
        c = self.conf
        keys = list(c.get(CONF_PROVIDERS, []))
        keys += [f"{PROVIDER_WEATHER_ENTITY}:{e}" for e in c.get(CONF_WEATHER_ENTITIES, [])]
        return keys

    @property
    def params(self) -> FusionParams:
        c = self.conf
        p = FusionParams(
            latitude=c.get(CONF_LATITUDE, self.hass.config.latitude),
            longitude=c.get(CONF_LONGITUDE, self.hass.config.longitude),
            elevation=float(c.get(CONF_ELEVATION, self.hass.config.elevation or 0)),
            weighting=c.get(CONF_WEIGHTING, "auto"),
            pressure_mode=c.get(CONF_PRESSURE_MODE, "auto"),
            rain_correction=bool(c.get(CONF_RAIN_CORRECTION, True)),
        )
        for attr, key in (
            ("tau_temperature_h", CONF_TAU_TEMPERATURE),
            ("tau_humidity_h", CONF_TAU_HUMIDITY),
            ("tau_wind_h", CONF_TAU_WIND),
            ("tau_pressure_h", CONF_TAU_PRESSURE),
            ("dev_temperature", CONF_DEV_TEMPERATURE),
            ("dev_pressure", CONF_DEV_PRESSURE),
            ("dev_humidity", CONF_DEV_HUMIDITY),
        ):
            if key in c:
                setattr(p, attr, float(c[key]))
        if CONF_MAX_AGE_TEMP in c:
            for v in ("temperature", "humidity", "pressure"):
                p.max_age_min[v] = float(c[CONF_MAX_AGE_TEMP])
        if CONF_MAX_AGE_WIND in c:
            for v in ("wind_speed", "wind_gust", "wind_bearing"):
                p.max_age_min[v] = float(c[CONF_MAX_AGE_WIND])
        return p

    @property
    def station_entities(self) -> dict[str, str]:
        return {v: e for v, e in (self.conf.get(CONF_STATION) or {}).items() if e}

    # ------------------------------------------------------------------ Speicher
    async def _async_setup(self) -> None:
        data = await self._store.async_load() or {}
        self.fusion_state = FusionState.from_dict(data.get("state"))
        for name, d in (data.get("providers") or {}).items():
            if name in self.provider_keys and (p := provider_from_dict(name, d)):
                self.providers[name] = p
        self.history = StationHistory.from_dict(data.get("station_hist"))
        for t, v in data.get("rain_hist") or []:
            try:
                self._rain_hist.append((dt_util.parse_datetime(t) or dt_util.utcnow(), float(v)))
            except (TypeError, ValueError):
                continue
        ents = list(self.station_entities.values())
        if ents:
            self.config_entry.async_on_unload(
                async_track_state_change_event(self.hass, ents, self._station_changed)
            )

    def _data_to_save(self) -> dict[str, Any]:
        return {
            "state": self.fusion_state.to_dict(),
            "providers": {n: provider_to_dict(p) for n, p in self.providers.items()},
            "rain_hist": [[t.isoformat(), v] for t, v in self._rain_hist],
            "station_hist": self.history.to_dict(),
        }

    @callback
    def _station_changed(self, event: Event) -> None:
        """Stationswert hat sich geändert -> (gedrosselt) neu rechnen."""
        now = dt_util.utcnow()
        if (now - self._last_trigger).total_seconds() < 20:
            return
        self._last_trigger = now
        self.config_entry.async_create_background_task(
            self.hass, self.async_request_refresh(), "weather_fusion_station_refresh"
        )

    # ------------------------------------------------------------------ Anbieter
    async def _fetch_provider(self, key: str) -> list[HourPoint] | None:
        c = self.conf
        p = self.params
        session = async_get_clientsession(self.hass)
        if key in OPEN_METEO_MODELS:
            return await api.fetch_open_meteo(session, key, p.latitude, p.longitude, p.elevation)
        if key == PROVIDER_MET_NO:
            pts, lm = await api.fetch_metno(
                session, p.latitude, p.longitude, c.get(CONF_CONTACT, ""), self._last_modified.get(key)
            )
            if lm:
                self._last_modified[key] = lm
            return pts
        if key == PROVIDER_BRIGHT_SKY:
            return await api.fetch_brightsky(
                session, p.latitude, p.longitude, dt_util.now().date()
            )
        if key.startswith(f"{PROVIDER_WEATHER_ENTITY}:"):
            return await self._fetch_weather_entity(key.split(":", 1)[1])
        raise api.ProviderError(f"Unbekannter Anbieter {key}")

    async def _fetch_weather_entity(self, entity_id: str) -> list[HourPoint]:
        try:
            resp = await self.hass.services.async_call(
                "weather", "get_forecasts", {"type": "hourly", "entity_id": entity_id},
                blocking=True, return_response=True,
            )
        except Exception as err:  # noqa: BLE001 - HA wirft hier unterschiedliche Fehler
            raise api.ProviderError(f"{entity_id}: {err}") from err
        fc = ((resp or {}).get(entity_id) or {}).get("forecast") or []
        st = self.hass.states.get(entity_id)
        a = st.attributes if st else {}
        pts = parse_ha_forecast(
            fc,
            {
                "temperature": a.get("temperature_unit"),
                "wind_speed": a.get("wind_speed_unit"),
                "pressure": a.get("pressure_unit"),
                "precipitation": a.get("precipitation_unit"),
            },
        )
        if not pts:
            raise api.ProviderError(f"{entity_id}: keine stündliche Vorhersage")
        return pts

    async def _refresh_providers(self, now: datetime) -> None:
        interval = max(MIN_INTERVAL, int(self.conf.get(CONF_INTERVAL, DEFAULT_INTERVAL)))
        keys = self.provider_keys
        for k in list(self.providers):
            if k not in keys:  # Anbieter in den Optionen entfernt
                self.providers.pop(k)
        due = [k for k in keys if self._next_fetch.get(k, now) <= now]
        if not due:
            return
        results = await asyncio.gather(*(self._fetch_provider(k) for k in due), return_exceptions=True)
        for k, r in zip(due, results):
            if isinstance(r, BaseException):
                if isinstance(r, asyncio.CancelledError):
                    raise r
                n = self._fail[k] = self._fail.get(k, 0) + 1
                self.provider_errors[k] = str(r)
                self._next_fetch[k] = now + timedelta(minutes=min(10 * 2 ** (n - 1), 60))
                _LOGGER.warning("Anbieter %s nicht erreichbar (Versuch %s): %s", k, n, r)
                continue
            self._fail[k] = 0
            self.provider_errors.pop(k, None)
            self.provider_last_ok[k] = now
            self._next_fetch[k] = now + timedelta(minutes=interval)
            if r is None and k in self.providers:  # 304: unverändert
                self.providers[k].fetched_at = now
            elif r is not None:
                self.providers[k] = ProviderForecast(k, now, r)

    # ------------------------------------------------------------------- Station
    def _read_station(self, now: datetime) -> tuple[StationReading | None, set[str]]:
        mapping = self.station_entities
        if not mapping:
            return None, set()
        values: dict[str, float] = {}
        ages: dict[str, float] = {}
        for var, eid in mapping.items():
            st = self.hass.states.get(eid)
            if st is None or st.state in (STATE_UNKNOWN, STATE_UNAVAILABLE, "", "None"):
                continue
            if var == "rain_detected":
                # binary_sensor: on = Regen erkannt, off = trocken
                word = str(st.state).strip().lower()
                if word in ("on", "true", "yes", "wet", "raining", "rain", "1", "hail", "rain_hail", "snow", "sleet"):
                    raw = 1.0
                elif word in ("off", "false", "no", "dry", "0", "none"):
                    raw = 0.0
                else:
                    continue
            else:
                try:
                    raw = float(st.state)
                except ValueError:
                    continue
            values[var] = _unit_convert(var, raw, st.attributes.get("unit_of_measurement"))
            ts = getattr(st, "last_reported", None) or st.last_updated
            ages[var] = max(0.0, (now - ts).total_seconds())
        if "rain_total" in values:
            if rainmod.is_reset(self._rain_hist, values["rain_total"]):
                self._rain_resets = [*[t for t in self._rain_resets if now - t <= timedelta(hours=24)], now]
            self._rain_hist = rainmod.add_sample(self._rain_hist, now, values["rain_total"])
        if "rain_total" in values and rainmod.counter_like(self._rain_resets, now):
            r24 = rainmod.rolling_24h(self._rain_hist, now, values["rain_total"])
            if r24 is not None and "rain_24h" not in values:
                values["rain_24h"] = r24
                ages["rain_24h"] = 0.0
            # Nur Regenzähler, keine Regenrate: „es regnet gerade“ aus dem Zähler ableiten.
            # Nur ein erkannter Regen wird übernommen; „trocken“ bleibt unbekannt, weil ein
            # träger Zähler sonst eine Regenvorhersage fälschlich abwerten könnte.
            # (auch wenn die Station zwischen zwei Kippungen eine Rate von 0 meldet)
            if values.get("rain_rate") is None or values["rain_rate"] < 0.1:
                rr = rainmod.recent_rate(self._rain_hist, now, values["rain_total"])
                if rr is not None and rr >= 0.1:
                    values["rain_rate"] = rr
                    ages["rain_rate"] = 0.0
        return StationReading(values, ages), set(mapping)

    # -------------------------------------------------------------------- Update
    async def _async_update_data(self) -> FusionResult:
        now = dt_util.utcnow()
        await self._refresh_providers(now)
        reading, configured = self._read_station(now)
        tz = dt_util.get_default_time_zone()
        provs = list(self.providers.values())
        try:
            result, self._prev_ok = await self.hass.async_add_executor_job(
                run_fusion,
                provs, reading, self.fusion_state, self.params, now, tz,
                self._prev_ok, configured, len(self.provider_keys),
            )
        except Exception as err:  # noqa: BLE001 - Rechenfehler sichtbar machen statt still zu scheitern
            _LOGGER.exception("Fusionsberechnung fehlgeschlagen")
            raise UpdateFailed(f"Fusionsberechnung fehlgeschlagen: {err}") from err
        self.history.add(
            now,
            result.station_now,
            rain_total=(
                reading.values.get("rain_total")
                if reading and rainmod.counter_like(self._rain_resets, now)
                else None
            ),
            rain_rate=result.station_now.get("rain_rate"),
        )
        self._store.async_delay_save(self._data_to_save, 120)
        return result

    async def async_flush(self) -> None:
        """Lernzustand sofort speichern (beim Entladen)."""
        await self._store.async_save(self._data_to_save())
