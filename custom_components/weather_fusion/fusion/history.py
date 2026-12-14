"""Stundenverlauf der Stationswerte (reines Python).

Der Fusionskern kennt nur den aktuellen Messwert. Für die Darstellung
"Eigene Station" in der Karte wird hier je Stunde ein Mittelwert (Böen: Maximum,
Richtung: Vektormittel, Regen: Summe) gesammelt und mitgespeichert.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Any

from .units import floor_hour, to_utc

MEAN_VARS = ("temperature", "humidity", "pressure", "wind_speed", "radiation", "uv_index")
KEEP_H = 48
MAX_RAIN_STEP_MM = 50.0  # grösserer Sprung des Zählers = Reset/Fehler, kein Regen


class StationHistory:
    def __init__(self, buckets: dict[str, dict[str, Any]] | None = None) -> None:
        self.buckets: dict[str, dict[str, Any]] = buckets or {}
        self._last_total: float | None = None
        self._last_t: datetime | None = None

    # ----------------------------------------------------------------- Erfassen
    def add(
        self,
        now: datetime,
        values: dict[str, float],
        rain_total: float | None = None,
        rain_rate: float | None = None,
    ) -> None:
        now = to_utc(now)
        key = floor_hour(now).isoformat()
        b = self.buckets.setdefault(key, {"sum": {}, "n": {}, "gust": None, "dx": 0.0, "dy": 0.0, "rain": 0.0})
        for var in MEAN_VARS:
            if var in values and values[var] is not None:
                b["sum"][var] = b["sum"].get(var, 0.0) + values[var]
                b["n"][var] = b["n"].get(var, 0) + 1
        if values.get("wind_gust") is not None:
            b["gust"] = max(b["gust"] or 0.0, values["wind_gust"])
        if values.get("wind_bearing") is not None:
            rad = math.radians(values["wind_bearing"])
            b["dx"] += math.cos(rad)
            b["dy"] += math.sin(rad)

        inc = None
        if rain_total is not None:
            if self._last_total is not None:
                d = rain_total - self._last_total
                if 0.0 <= d < MAX_RAIN_STEP_MM:
                    inc = d
            self._last_total = rain_total
        elif rain_rate is not None and self._last_t is not None:
            dt_h = min((now - self._last_t).total_seconds() / 3600.0, 0.25)
            inc = max(0.0, rain_rate) * dt_h
        self._last_t = now
        if inc:
            b["rain"] += inc

        cutoff = floor_hour(now) - timedelta(hours=KEEP_H)
        self.buckets = {k: v for k, v in self.buckets.items() if datetime.fromisoformat(k) >= cutoff}

    # ------------------------------------------------------------------ Ausgabe
    def to_list(self, now: datetime, hours: int = 24) -> list[dict[str, Any]]:
        """Stundenwerte der letzten `hours` Stunden (inkl. laufender Stunde), aufsteigend."""
        now = to_utc(now)
        start = floor_hour(now) - timedelta(hours=hours)
        out: list[dict[str, Any]] = []
        for key in sorted(self.buckets):
            t = datetime.fromisoformat(key)
            if t < start:
                continue
            b = self.buckets[key]
            row: dict[str, Any] = {"datetime": key}
            for var in MEAN_VARS:
                n = b["n"].get(var)
                if n:
                    row[var] = round(b["sum"][var] / n, 1)
            if b["gust"] is not None:
                row["wind_gust"] = round(b["gust"], 1)
            if abs(b["dx"]) > 1e-9 or abs(b["dy"]) > 1e-9:
                row["wind_bearing"] = round(math.degrees(math.atan2(b["dy"], b["dx"])) % 360.0)
            row["precipitation"] = round(b["rain"], 2)
            out.append(row)
        return out

    # ------------------------------------------------------------ Persistenz
    def to_dict(self) -> dict[str, Any]:
        return {"buckets": self.buckets}

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "StationHistory":
        try:
            raw = (data or {}).get("buckets") or {}
            buckets: dict[str, dict[str, Any]] = {}
            for k, b in raw.items():
                datetime.fromisoformat(k)  # Format prüfen
                buckets[k] = {
                    "sum": {v: float(x) for v, x in b.get("sum", {}).items()},
                    "n": {v: int(x) for v, x in b.get("n", {}).items()},
                    "gust": None if b.get("gust") is None else float(b["gust"]),
                    "dx": float(b.get("dx", 0.0)),
                    "dy": float(b.get("dy", 0.0)),
                    "rain": float(b.get("rain", 0.0)),
                }
            return cls(buckets)
        except (TypeError, ValueError, AttributeError):
            return cls()
