"""Konstanten für Weather Fusion."""
from __future__ import annotations

DOMAIN = "weather_fusion"
VERSION = "0.3.0"

CARD_URL = f"/{DOMAIN}/weather-fusion-card.js"

# Konfiguration (entry.data, wird durch entry.options überlagert)
CONF_PROVIDERS = "providers"
CONF_WEATHER_ENTITIES = "weather_entities"
CONF_STATION = "station"  # dict: Variable -> entity_id
CONF_CONTACT = "contact"  # Pflicht bei MET Norway (User-Agent)
CONF_INTERVAL = "provider_interval"  # Minuten
CONF_WEIGHTING = "weighting"
CONF_PRESSURE_MODE = "pressure_mode"
CONF_ELEVATION = "elevation"
CONF_RAIN_CORRECTION = "rain_correction"
CONF_TAU_TEMPERATURE = "tau_temperature_h"
CONF_TAU_HUMIDITY = "tau_humidity_h"
CONF_TAU_WIND = "tau_wind_h"
CONF_TAU_PRESSURE = "tau_pressure_h"
CONF_DEV_TEMPERATURE = "dev_temperature"
CONF_DEV_PRESSURE = "dev_pressure"
CONF_DEV_HUMIDITY = "dev_humidity"
CONF_MAX_AGE_TEMP = "max_age_temperature_min"
CONF_MAX_AGE_WIND = "max_age_wind_min"
CONF_FORECAST_HOURS = "forecast_hours"  # Länge der stündlichen Vorhersage
CONF_UPDATE_MINUTES = "update_minutes"  # Neuberechnung (Minuten)

PROVIDER_OPEN_METEO = "open_meteo"
PROVIDER_OPEN_METEO_ICON = "open_meteo_icon"
PROVIDER_OPEN_METEO_ECMWF = "open_meteo_ecmwf"
PROVIDER_MET_NO = "met_no"
PROVIDER_BRIGHT_SKY = "bright_sky"
PROVIDER_WEATHER_ENTITY = "weather_entity"  # Präfix: weather_entity:<entity_id>

BUILTIN_PROVIDERS = (
    PROVIDER_OPEN_METEO_ICON,
    PROVIDER_OPEN_METEO_ECMWF,
    PROVIDER_OPEN_METEO,
    PROVIDER_BRIGHT_SKY,
    PROVIDER_MET_NO,
)

DEFAULT_INTERVAL = 60
DEFAULT_FORECAST_HOURS = 96
DEFAULT_UPDATE_MINUTES = 5
MIN_INTERVAL = 15
UPDATE_SECONDS = 300
REFRESH_COOLDOWN = 60.0

STORE_VERSION = 1

SERVICE_GET_FORECAST = "get_forecast"
