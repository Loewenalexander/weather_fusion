"""Datenmodelle des Fusionskerns (reines Python, keine HA-Abhängigkeit)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

# Einheiten im gesamten Kern:
#   Temperatur °C, Druck hPa (auf Meereshöhe), Wind km/h, Niederschlag mm,
#   Strahlung W/m² (Globalstrahlung horizontal), Bewölkung/Feuchte %.
INSTANT_VARS = (
    "temperature",
    "humidity",
    "pressure",
    "wind_speed",
    "wind_gust",
    "wind_bearing",
    "cloud_cover",
)
# Variablen, die gegen die Station korrigiert werden (additiver Versatz)
BIAS_VARS = ("temperature", "humidity", "pressure", "wind_speed")


@dataclass
class HourPoint:
    """Eine Stunde (Zeitstempel = Beginn der Stunde, UTC)."""

    time: datetime
    temperature: float | None = None
    humidity: float | None = None
    pressure: float | None = None  # hPa auf Meereshöhe
    wind_speed: float | None = None
    wind_gust: float | None = None
    wind_bearing: float | None = None
    cloud_cover: float | None = None
    precipitation: float | None = None  # mm in der Stunde ab `time`
    precip_prob: float | None = None
    radiation: float | None = None  # W/m² Mittel der Stunde ab `time`
    condition: str | None = None  # HA-Zustandsname
    uv_index: float | None = None  # UV-Index (Mittel der Stunde ab `time`)
    visibility: float | None = None  # Sichtweite in km


@dataclass
class ProviderForecast:
    name: str
    fetched_at: datetime
    points: list[HourPoint] = field(default_factory=list)

    def by_time(self) -> dict[datetime, HourPoint]:
        return {p.time: p for p in self.points}


@dataclass
class StationReading:
    """Momentaufnahme der lokalen Station.

    values: Einheiten wie oben, ausser `pressure` (so wie gemessen, siehe
    pressure_mode) und `rain_total` (kumulierter Zähler in mm).
    ages_s: Sekunden seit der letzten Meldung je Wert.
    """

    values: dict[str, float] = field(default_factory=dict)
    ages_s: dict[str, float] = field(default_factory=dict)


@dataclass
class FusedHour:
    time: datetime
    temperature: float | None = None
    humidity: float | None = None
    pressure: float | None = None
    wind_speed: float | None = None
    wind_gust: float | None = None
    wind_bearing: float | None = None
    cloud_cover: float | None = None
    precipitation: float | None = None
    precip_prob: float | None = None
    radiation: float | None = None
    condition: str | None = None
    n_sources: int = 0
    spread_temperature: float | None = None  # Streuung der Anbieter (K)
    corrected: bool = False
    uv_index: float | None = None
    uv_estimated: bool = False  # UV aus Sonnenstand/Bewölkung geschätzt (kein Anbieterwert)
    visibility: float | None = None  # km
    dew_point: float | None = None  # abgeleitet aus Temperatur und Feuchte
    apparent_temperature: float | None = None


@dataclass
class FusionState:
    """Persistenter Lernzustand (wird über HA-Store gespeichert)."""

    bias: dict[str, float] = field(default_factory=dict)  # persistenter Versatz
    updated: dict[str, str] = field(default_factory=dict)  # Zeitstempel je Lernwert (ISO)
    mae: dict[str, dict[str, float]] = field(default_factory=dict)  # prov->var->MAE
    mae_n: dict[str, dict[str, int]] = field(default_factory=dict)
    rain_ratio: float = 1.0
    pressure_mode: str | None = None  # "absolute" | "msl" (aufgelöst)

    def to_dict(self) -> dict[str, Any]:
        return {
            "bias": self.bias,
            "updated": self.updated,
            "mae": self.mae,
            "mae_n": self.mae_n,
            "rain_ratio": self.rain_ratio,
            "pressure_mode": self.pressure_mode,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "FusionState":
        if not data:
            return cls()
        try:
            return cls(
                bias={k: float(v) for k, v in data.get("bias", {}).items()},
                updated={k: str(v) for k, v in data.get("updated", {}).items()},
                mae={
                    p: {k: float(v) for k, v in d.items()}
                    for p, d in data.get("mae", {}).items()
                },
                mae_n={
                    p: {k: int(v) for k, v in d.items()}
                    for p, d in data.get("mae_n", {}).items()
                },
                rain_ratio=float(data.get("rain_ratio", 1.0)),
                pressure_mode=data.get("pressure_mode"),
            )
        except (TypeError, ValueError, AttributeError):
            return cls()  # defekter Speicher -> sauber neu beginnen


@dataclass
class FusionParams:
    """Alle einstellbaren Parameter des Kerns."""

    elevation: float = 0.0
    latitude: float = 50.0
    longitude: float = 9.0
    horizon_h: int = 168
    weighting: str = "auto"  # auto | equal | best
    pressure_mode: str = "auto"  # auto | absolute | msl
    tau_temperature_h: float = 12.0
    tau_humidity_h: float = 6.0
    tau_wind_h: float = 3.0
    tau_pressure_h: float = 48.0
    persistent_halflife_h: float = 72.0
    max_provider_age_h: float = 12.0
    # Plausibilität Station
    max_age_min: dict[str, float] = field(
        default_factory=lambda: {
            "temperature": 180.0,
            "humidity": 180.0,
            "pressure": 180.0,
            "wind_speed": 30.0,
            "wind_gust": 30.0,
            "wind_bearing": 30.0,
            "rain_rate": 180.0,
            "rain_total": 360.0,
            "rain_detected": 240.0,  # ein hängender „an“-Schalter soll nicht ewig Regen anzeigen
            "radiation": 60.0,
            "uv_index": 60.0,
        }
    )
    dev_temperature: float = 8.0  # K Abweichung zum Anbieter-Mittel
    dev_humidity: float = 45.0
    dev_pressure: float = 12.0
    rain_correction: bool = True
    mae_halflife_h: float = 72.0
    illuminance_lux_per_wm2: float = 126.7  # Näherung für Sonnenlicht


@dataclass
class FusionResult:
    """Ergebnis eines Fusionslaufs."""

    hourly: list[FusedHour]
    current: dict[str, Any]
    current_source: dict[str, str]
    daily: list[dict[str, Any]]
    station_flags: dict[str, str]
    provider_weights: dict[str, dict[str, float]]
    best_provider: str | None
    used_providers: list[str]
    deltas: dict[str, float]
    quality: str  # full | providers_only | station_only | degraded | unavailable
    rain_ratio: float
    pressure_mode: str | None
    # Reine Online-Prognose (Anbieter-Mittel OHNE Abgleich mit der Station)
    online_hourly: list[FusedHour] = field(default_factory=list)
    online_current: dict[str, Any] = field(default_factory=dict)
    online_daily: list[dict[str, Any]] = field(default_factory=list)
    # Plausible Stationswerte dieses Laufs (für den Verlauf) und Astronomie
    station_now: dict[str, float] = field(default_factory=dict)
    astro: dict[str, Any] = field(default_factory=dict)
