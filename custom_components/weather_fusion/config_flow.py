"""Einrichtung und nachträgliche Änderung (alles grafisch, nichts in YAML)."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    LocationSelector,
    LocationSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    BUILTIN_PROVIDERS,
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
    PROVIDER_OPEN_METEO,
    PROVIDER_OPEN_METEO_ECMWF,
    PROVIDER_OPEN_METEO_ICON,
)
from .station_discovery import (
    STATION_VARS,
    EntityInfo,
    candidate_devices,
    guess_mapping,
)

DEVICE_NONE = "__none__"
DEVICE_MANUAL = "__manual__"


def _num(lo: float, hi: float, step: float, unit: str | None = None) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=lo, max=hi, step=step, mode=NumberSelectorMode.BOX, unit_of_measurement=unit)
    )


def _select(options: list[str], key: str, multiple: bool = False) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=options,
            multiple=multiple,
            translation_key=key,
            mode=SelectSelectorMode.DROPDOWN if not multiple else SelectSelectorMode.LIST,
        )
    )


def collect_entity_infos(hass: HomeAssistant) -> tuple[list[EntityInfo], dict[str, str]]:
    """Alle Sensoren der Registry sammeln (für die Stationserkennung)."""
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    infos: list[EntityInfo] = []
    names: dict[str, str] = {}
    for e in ent_reg.entities.values():
        if e.domain != "sensor" or e.disabled_by or e.platform == DOMAIN:
            continue
        state = hass.states.get(e.entity_id)
        unit = (state.attributes.get("unit_of_measurement") if state else None) or e.unit_of_measurement
        infos.append(
            EntityInfo(
                entity_id=e.entity_id,
                device_class=e.device_class or e.original_device_class,
                unit=unit,
                name=e.name or e.original_name or "",
                translation_key=e.translation_key,
                device_id=e.device_id,
                state_class=(state.attributes.get("state_class") if state else None),
            )
        )
        if e.device_id and e.device_id not in names:
            dev = dev_reg.async_get(e.device_id)
            if dev:
                names[e.device_id] = dev.name_by_user or dev.name or e.device_id
    return infos, names


def _station_schema(suggest: dict[str, str]) -> vol.Schema:
    fields: dict[Any, Any] = {}
    for var in STATION_VARS:
        key = vol.Optional(var, description={"suggested_value": suggest.get(var)})
        domain = ["binary_sensor", "sensor"] if var == "rain_detected" else "sensor"
        fields[key] = EntitySelector(EntitySelectorConfig(domain=domain))
    fields[vol.Required(CONF_PRESSURE_MODE, default="auto")] = _select(["auto", "absolute", "msl"], "pressure_mode")
    return vol.Schema(fields)


def _mapping_from_input(user_input: dict[str, Any]) -> dict[str, str]:
    return {v: user_input[v] for v in STATION_VARS if user_input.get(v)}


class WeatherFusionConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}
        self._suggest: dict[str, str] = {}
        self._cands: dict[str, list[EntityInfo]] = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "WeatherFusionOptionsFlow":
        return WeatherFusionOptionsFlow()

    # ------------------------------------------------------------ Willkommen (nur Beschreibung)
    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return await self.async_step_location()
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    # ------------------------------------------------------------ Schritt 1: Standort
    async def async_step_location(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            loc = user_input["location"]
            lat, lon = float(loc[CONF_LATITUDE]), float(loc[CONF_LONGITUDE])
            await self.async_set_unique_id(f"{lat:.3f},{lon:.3f}")
            self._abort_if_unique_id_configured()
            self._data = {
                CONF_NAME: user_input[CONF_NAME],
                CONF_LATITUDE: lat,
                CONF_LONGITUDE: lon,
                CONF_ELEVATION: float(user_input[CONF_ELEVATION]),
                CONF_INTERVAL: DEFAULT_INTERVAL,
            }
            return await self.async_step_provider_mode()

        cfg = self.hass.config
        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default="Weather Fusion"): TextSelector(),
                vol.Required("location", default={CONF_LATITUDE: cfg.latitude, CONF_LONGITUDE: cfg.longitude}): LocationSelector(
                    LocationSelectorConfig(radius=False)
                ),
                vol.Required(CONF_ELEVATION, default=float(cfg.elevation or 0)): _num(-400, 5000, 1, "m"),
            }
        )
        return self.async_show_form(step_id="location", data_schema=schema)

    # ------------------------------------------------------------ Schritt 2: Online-Anbieter
    def _recommended_providers(self) -> list[str]:
        # Zwei unabhängige Modelle (DWD ICON, ECMWF) + DWD-MOSMIX in Deutschland
        providers = [PROVIDER_OPEN_METEO_ICON, PROVIDER_OPEN_METEO_ECMWF]
        providers.append(PROVIDER_BRIGHT_SKY if self.hass.config.country == "DE" else PROVIDER_OPEN_METEO)
        return providers

    async def async_step_provider_mode(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            if user_input["provider_mode"] == "auto":
                self._data.update(
                    {
                        CONF_PROVIDERS: self._recommended_providers(),
                        CONF_WEATHER_ENTITIES: [],
                        CONF_CONTACT: "",
                        CONF_WEIGHTING: "auto",
                    }
                )
                return await self.async_step_station()
            return await self.async_step_providers()
        schema = vol.Schema(
            {vol.Required("provider_mode", default="auto"): _select(["auto", "custom"], "provider_mode_choice")}
        )
        return self.async_show_form(step_id="provider_mode", data_schema=schema)

    async def async_step_providers(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            providers = user_input.get(CONF_PROVIDERS, [])
            ents = user_input.get(CONF_WEATHER_ENTITIES, [])
            contact = (user_input.get(CONF_CONTACT) or "").strip()
            if not providers and not ents:
                errors["base"] = "no_provider"
            elif PROVIDER_MET_NO in providers and not contact:
                errors[CONF_CONTACT] = "contact_required"
            if not errors:
                self._data.update(
                    {
                        CONF_PROVIDERS: providers,
                        CONF_WEATHER_ENTITIES: ents,
                        CONF_CONTACT: contact,
                        CONF_WEIGHTING: user_input[CONF_WEIGHTING],
                    }
                )
                return await self.async_step_station()
        schema = vol.Schema(
            {
                vol.Required(CONF_PROVIDERS, default=self._recommended_providers()): _select(
                    list(BUILTIN_PROVIDERS), "providers", True
                ),
                vol.Optional(CONF_WEATHER_ENTITIES): EntitySelector(EntitySelectorConfig(domain="weather", multiple=True)),
                vol.Optional(CONF_CONTACT): TextSelector(),
                vol.Required(CONF_WEIGHTING, default="auto"): _select(["auto", "equal", "best"], "weighting"),
            }
        )
        return self.async_show_form(
            step_id="providers", data_schema=self.add_suggested_values_to_schema(schema, user_input), errors=errors
        )

    # ------------------------------------------------------------ Schritt 2: Station wählen
    async def async_step_station(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        infos, names = collect_entity_infos(self.hass)
        self._cands = candidate_devices(infos)
        if user_input is not None:
            choice = user_input["device"]
            if choice == DEVICE_NONE:
                self._data[CONF_STATION] = {}
                self._data[CONF_PRESSURE_MODE] = "auto"
                return self.async_create_entry(title=self._data[CONF_NAME], data=self._data)
            self._suggest = guess_mapping(self._cands[choice]) if choice in self._cands else {}
            return await self.async_step_station_map()

        options = [
            SelectOptionDict(value=dev, label=f"{names.get(dev, dev)} ({len(guess_mapping(ents))} Werte erkannt)")
            for dev, ents in self._cands.items()
        ]
        options.append(SelectOptionDict(value=DEVICE_MANUAL, label="Manuell auswählen / Manual selection"))
        options.append(SelectOptionDict(value=DEVICE_NONE, label="Keine eigene Station / No local station"))
        default = options[0]["value"]
        schema = vol.Schema(
            {
                vol.Required("device", default=default): SelectSelector(
                    SelectSelectorConfig(options=options, mode=SelectSelectorMode.LIST)
                )
            }
        )
        return self.async_show_form(
            step_id="station",
            data_schema=schema,
            description_placeholders={"found": str(len(self._cands))},
        )

    async def async_step_station_map(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._data[CONF_STATION] = _mapping_from_input(user_input)
            self._data[CONF_PRESSURE_MODE] = user_input[CONF_PRESSURE_MODE]
            return self.async_create_entry(title=self._data[CONF_NAME], data=self._data)
        return self.async_show_form(step_id="station_map", data_schema=_station_schema(self._suggest))


class WeatherFusionOptionsFlow(OptionsFlowWithReload):
    """Alle Einstellungen später änderbar; speichert und lädt die Integration neu."""

    @property
    def _conf(self) -> dict[str, Any]:
        return {**self.config_entry.data, **self.config_entry.options}

    def _save(self, **new: Any) -> ConfigFlowResult:
        return self.async_create_entry(data={**self.config_entry.options, **new})

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(
            step_id="init", menu_options=["providers", "station", "tuning", "plausibility"]
        )

    async def async_step_providers(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            providers = user_input.get(CONF_PROVIDERS, [])
            ents = user_input.get(CONF_WEATHER_ENTITIES, [])
            contact = (user_input.get(CONF_CONTACT) or "").strip()
            if not providers and not ents:
                errors["base"] = "no_provider"
            elif PROVIDER_MET_NO in providers and not contact:
                errors[CONF_CONTACT] = "contact_required"
            if not errors:
                return self._save(
                    **{
                        CONF_PROVIDERS: providers,
                        CONF_WEATHER_ENTITIES: ents,
                        CONF_CONTACT: contact,
                        CONF_INTERVAL: int(user_input[CONF_INTERVAL]),
                        CONF_WEIGHTING: user_input[CONF_WEIGHTING],
                    }
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_PROVIDERS): _select(list(BUILTIN_PROVIDERS), "providers", True),
                vol.Optional(CONF_WEATHER_ENTITIES): EntitySelector(EntitySelectorConfig(domain="weather", multiple=True)),
                vol.Optional(CONF_CONTACT): TextSelector(),
                vol.Required(CONF_INTERVAL, default=DEFAULT_INTERVAL): _num(MIN_INTERVAL, 360, 5, "min"),
                vol.Required(CONF_WEIGHTING, default="auto"): _select(["auto", "equal", "best"], "weighting"),
            }
        )
        return self.async_show_form(
            step_id="providers",
            data_schema=self.add_suggested_values_to_schema(schema, user_input or self._conf),
            errors=errors,
        )

    async def async_step_station(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self._save(
                **{CONF_STATION: _mapping_from_input(user_input), CONF_PRESSURE_MODE: user_input[CONF_PRESSURE_MODE]}
            )
        current = dict(self._conf.get(CONF_STATION) or {})
        schema = _station_schema(current)
        return self.async_show_form(
            step_id="station",
            data_schema=self.add_suggested_values_to_schema(schema, {CONF_PRESSURE_MODE: self._conf.get(CONF_PRESSURE_MODE, "auto")}),
        )

    async def async_step_tuning(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self._save(**{k: v for k, v in user_input.items()})
        schema = vol.Schema(
            {
                vol.Required(CONF_ELEVATION, default=float(self.hass.config.elevation or 0)): _num(-400, 5000, 1, "m"),
                vol.Required(CONF_RAIN_CORRECTION, default=True): BooleanSelector(),
                vol.Required(CONF_TAU_TEMPERATURE, default=12.0): _num(1, 96, 1, "h"),
                vol.Required(CONF_TAU_HUMIDITY, default=6.0): _num(1, 96, 1, "h"),
                vol.Required(CONF_TAU_WIND, default=3.0): _num(1, 96, 1, "h"),
                vol.Required(CONF_TAU_PRESSURE, default=48.0): _num(1, 240, 1, "h"),
            }
        )
        return self.async_show_form(
            step_id="tuning", data_schema=self.add_suggested_values_to_schema(schema, self._conf)
        )

    async def async_step_plausibility(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self._save(**{k: v for k, v in user_input.items()})
        schema = vol.Schema(
            {
                vol.Required(CONF_DEV_TEMPERATURE, default=8.0): _num(1, 30, 0.5, "K"),
                vol.Required(CONF_DEV_HUMIDITY, default=45.0): _num(5, 100, 1, "%"),
                vol.Required(CONF_DEV_PRESSURE, default=12.0): _num(2, 50, 1, "hPa"),
                vol.Required(CONF_MAX_AGE_TEMP, default=180.0): _num(5, 1440, 5, "min"),
                vol.Required(CONF_MAX_AGE_WIND, default=30.0): _num(1, 240, 1, "min"),
            }
        )
        return self.async_show_form(
            step_id="plausibility", data_schema=self.add_suggested_values_to_schema(schema, self._conf)
        )
