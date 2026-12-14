"""Stationserkennung für verbreitete Stationen.

Die Sensor-NAMEN stammen aus der Dokumentation auf home-assistant.io (Ecowitt, WeatherFlow,
Netatmo-Altdoku). Die entity_ids sind daraus nach HA-Schema abgeleitet, NICHT von einem echten
System abgelesen – deshalb prüfen die Tests das Erkennungsverhalten, nicht exakte IDs der Hersteller.
"""
from datetime import datetime, timedelta, timezone

from custom_components.weather_fusion.coordinator import _unit_convert
from custom_components.weather_fusion.fusion import rain as rainmod
from custom_components.weather_fusion.station_discovery import EntityInfo, classify, guess_mapping

D = "dev"


def E(eid, dc, unit, name, sc=None):
    return EntityInfo(eid, dc, unit, name, device_id=D, state_class=sc)


def ecowitt():
    # Namen laut HA-Doku: Rain rate, Rainfall, Daily/Weekly/Monthly/Yearly rainfall, Rain state (binary)
    return [
        E("sensor.gw_outdoor_temperature", "temperature", "°F", "Outdoor temperature"),
        E("sensor.gw_indoor_temperature", "temperature", "°F", "Indoor temperature"),
        E("sensor.gw_soil_temperature_1", "temperature", "°F", "Soil temperature 1"),
        E("sensor.gw_outdoor_humidity", "humidity", "%", "Outdoor humidity"),
        E("sensor.gw_barometric_pressure", "pressure", "inHg", "Barometric pressure"),
        E("sensor.gw_wind_speed", "wind_speed", "mph", "Wind speed"),
        E("sensor.gw_wind_gust", "wind_speed", "mph", "Wind gust"),
        E("sensor.gw_wind_direction", None, "°", "Wind direction"),
        E("sensor.gw_rain_rate", "precipitation_intensity", "in/h", "Rain rate"),
        E("sensor.gw_rainfall", "precipitation", "in", "Rainfall", "total_increasing"),
        E("sensor.gw_daily_rainfall", "precipitation", "in", "Daily rainfall", "total_increasing"),
        E("sensor.gw_weekly_rainfall", "precipitation", "in", "Weekly rainfall", "total_increasing"),
        E("binary_sensor.gw_rain_state", None, None, "Rain state"),
        E("sensor.gw_solar_radiation", "irradiance", "W/m²", "Solar radiation"),
        E("sensor.gw_light_intensity", "illuminance", "lx", "Light intensity"),
        E("sensor.gw_uv_index", None, "UV index", "UV index"),
    ]


def weatherflow():
    # Namen laut HA-Doku: Precipitation (1-min-Menge), Precipitation intensity, Precipitation type,
    # Air pressure (Stationshöhe), Wind lull/gust/speed, Wet bulb, Vapor pressure, UV, Irradiance, Illuminance
    return [
        E("sensor.st_wet_bulb_temperature", "temperature", "°C", "Wet bulb temperature"),
        E("sensor.st_temperature", "temperature", "°C", "Temperature"),
        E("sensor.st_humidity", "humidity", "%", "Humidity"),
        E("sensor.st_vapor_pressure", "pressure", "hPa", "Vapor pressure"),
        E("sensor.st_air_pressure", "pressure", "hPa", "Air pressure"),
        E("sensor.st_lull", "wind_speed", "km/h", "Wind lull"),
        E("sensor.st_wind", "wind_speed", "km/h", "Wind speed"),
        E("sensor.st_wind_gust", "wind_speed", "km/h", "Wind gust"),
        E("sensor.st_wind_direction_average", None, "°", "Wind direction average"),
        E("sensor.st_wind_dir", None, "°", "Wind direction"),
        E("sensor.st_precipitation", "precipitation", "mm", "Precipitation", "measurement"),
        E("sensor.st_precipitation_intensity", "precipitation_intensity", "mm/h", "Precipitation intensity"),
        E("sensor.st_precipitation_type", "enum", None, "Precipitation type"),
        E("sensor.st_uv_index", None, None, "UV index"),
        E("sensor.st_irradiance", "irradiance", "W/m²", "Irradiance"),
        E("sensor.st_illuminance", "illuminance", "lx", "Illuminance"),
        E("sensor.st_lightning_last_distance", "distance", "km", "Lightning last distance"),
    ]


def netatmo():
    # Netatmo-Altdoku: rain, sum_rain_1 (letzte Stunde), sum_rain_24, WindStrength/GustStrength/WindAngle
    return [
        E("sensor.na_temperature", "temperature", "°C", "Temperature"),
        E("sensor.na_humidity", "humidity", "%", "Humidity"),
        E("sensor.na_pressure", "pressure", "mbar", "Pressure"),
        E("sensor.na_sum_rain_1", "precipitation", "mm", "Sum rain 1"),
        E("sensor.na_sum_rain_24", "precipitation", "mm", "Sum rain 24"),
        E("sensor.na_wind_strength", "wind_speed", "km/h", "Wind strength"),
        E("sensor.na_gust_strength", "wind_speed", "km/h", "Gust strength"),
        E("sensor.na_wind_angle", None, "°", "Wind angle"),
    ]


def test_ecowitt_imperial_units_and_distractors():
    m = guess_mapping(ecowitt())
    assert m["temperature"] == "sensor.gw_outdoor_temperature"  # nicht innen, nicht Boden
    assert m["pressure"] == "sensor.gw_barometric_pressure"
    assert m["wind_speed"] == "sensor.gw_wind_speed" and m["wind_gust"] == "sensor.gw_wind_gust"
    assert m["rain_rate"] == "sensor.gw_rain_rate"
    assert m["rain_total"] == "sensor.gw_rainfall"  # Tages-/Wochenwerte sind kein Zähler
    assert m["rain_detected"] == "binary_sensor.gw_rain_state"
    assert m["radiation"] == "sensor.gw_solar_radiation" and m["illuminance"] == "sensor.gw_light_intensity"
    assert m["uv_index"] == "sensor.gw_uv_index"
    assert m["wind_bearing"] == "sensor.gw_wind_direction"


def test_weatherflow_no_lull_vapor_wetbulb_or_minute_rain():
    m = guess_mapping(weatherflow())
    assert m["temperature"] == "sensor.st_temperature"  # nicht Feuchtkugel
    assert m["pressure"] == "sensor.st_air_pressure"  # nicht Dampfdruck
    assert m["wind_speed"] == "sensor.st_wind"  # nicht „lull“
    assert m["wind_gust"] == "sensor.st_wind_gust"
    assert m["wind_bearing"] == "sensor.st_wind_dir"  # nicht der Mittelwert
    assert m["rain_rate"] == "sensor.st_precipitation_intensity"
    assert "rain_total" not in m  # 1-min-Menge ist kein Zähler
    assert m["rain_detected"] == "sensor.st_precipitation_type"
    assert "lightning" not in " ".join(m.values())


def test_netatmo_hour_and_day_sums_are_not_counters():
    m = guess_mapping(netatmo())
    assert "rain_total" not in m and "rain_24h" not in m
    assert m["wind_speed"] == "sensor.na_wind_strength" and m["wind_gust"] == "sensor.na_gust_strength"
    assert m["wind_bearing"] == "sensor.na_wind_angle"
    assert m["pressure"] == "sensor.na_pressure"


def test_state_class_measurement_is_not_a_counter():
    assert classify(E("sensor.x_rain", "precipitation", "mm", "Rain", "measurement")) is None
    assert classify(E("sensor.x_rain", "precipitation", "mm", "Rain", "total_increasing")) == "rain_total"
    assert classify(E("sensor.x_rain", "precipitation", "mm", "Rain")) == "rain_total"  # unbekannt -> wie bisher


def test_units_imperial_roundtrip():
    assert abs(_unit_convert("temperature", 50.0, "°F") - 10.0) < 1e-9
    assert abs(_unit_convert("pressure", 29.92, "inHg") - 1013.2) < 0.2
    assert abs(_unit_convert("wind_speed", 10.0, "mph") - 16.09344) < 1e-6
    assert abs(_unit_convert("wind_speed", 10.0, "kn") - 18.52) < 1e-9
    assert abs(_unit_convert("rain_rate", 0.1, "in/h") - 2.54) < 1e-9
    assert abs(_unit_convert("rain_total", 1.0, "in") - 25.4) < 1e-9
    assert _unit_convert("illuminance", 20.0, "klx") == 20000.0
    assert _unit_convert("radiation", 0.5, "kW/m²") == 500.0


def test_counter_guard_detects_non_counter():
    t0 = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)
    # Tageszähler: ein Reset um Mitternacht ist erlaubt
    assert rainmod.counter_like([t0], t0 + timedelta(hours=1))
    # Stundensumme: laufend Rücksetzer -> kein Zähler
    resets = [t0 + timedelta(minutes=10 * i) for i in range(6)]
    assert not rainmod.counter_like(resets, t0 + timedelta(hours=2))
    # alte Rücksetzer (> 24 h) zählen nicht mehr
    assert rainmod.counter_like(resets, t0 + timedelta(hours=30))
    assert rainmod.is_reset([(t0, 5.0)], 4.0) and not rainmod.is_reset([(t0, 5.0)], 5.01)
    assert not rainmod.is_reset([], 0.0)
