"""Speichern/Laden der Anbieterdaten (damit nach einem Neustart ohne Netz Daten da sind)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .models import HourPoint, ProviderForecast

_FIELDS = (
    "temperature", "humidity", "pressure", "wind_speed", "wind_gust", "wind_bearing",
    "cloud_cover", "precipitation", "precip_prob", "radiation", "condition",
    "uv_index", "visibility",  # neu ab 0.2.0 – ältere Speicherstände haben kürzere Zeilen
)


def _dt(s: str) -> datetime:
    t = datetime.fromisoformat(s)
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t


def provider_to_dict(p: ProviderForecast) -> dict[str, Any]:
    return {
        "fetched_at": p.fetched_at.isoformat(),
        "points": [
            [pt.time.isoformat(), *[getattr(pt, f) for f in _FIELDS]] for pt in p.points
        ],
    }


def provider_from_dict(name: str, d: dict[str, Any]) -> ProviderForecast | None:
    try:
        pts = []
        for row in d["points"]:
            kw = dict(zip(_FIELDS, row[1:]))
            pts.append(HourPoint(time=_dt(row[0]), **kw))
        return ProviderForecast(name, _dt(d["fetched_at"]), pts)
    except (KeyError, TypeError, ValueError, IndexError):
        return None
