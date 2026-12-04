"""24-h-Regensumme aus einem kumulierten Regenzähler (reines Python)."""
from __future__ import annotations

from datetime import datetime, timedelta

MIN_SPACING = timedelta(minutes=10)
KEEP = timedelta(hours=27)


def add_sample(
    hist: list[tuple[datetime, float]], now: datetime, total: float
) -> list[tuple[datetime, float]]:
    """Messpunkt aufnehmen (höchstens alle 10 min). Zählerrückgang = Reset -> neu beginnen."""
    if hist and total < hist[-1][1] - 0.05:
        hist = []
    if not hist or now - hist[-1][0] >= MIN_SPACING:
        hist = [*hist, (now, total)]
    return [(t, v) for t, v in hist if now - t <= KEEP]


def rolling_24h(
    hist: list[tuple[datetime, float]], now: datetime, total: float, min_span_h: float = 20.0
) -> float | None:
    """Regen der letzten 24 h; None, solange weniger als `min_span_h` Verlauf vorliegt."""
    if not hist:
        return None
    target = now - timedelta(hours=24)
    old = [(t, v) for t, v in hist if t <= now - timedelta(hours=min_span_h)]
    if not old:
        return None
    # Messpunkt, der 24 h zurück am nächsten liegt (nicht jünger als min_span_h)
    t0, v0 = min(old, key=lambda x: abs((x[0] - target).total_seconds()))
    span_h = (now - t0).total_seconds() / 3600.0
    diff = max(0.0, total - v0)
    return diff * (24.0 / span_h) if span_h > 24.0 else diff
