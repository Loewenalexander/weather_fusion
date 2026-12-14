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


def is_reset(hist: list[tuple[datetime, float]], total: float) -> bool:
    """Ist der neue Wert kleiner als der letzte Messpunkt (Zähler-Reset)?"""
    return bool(hist) and total < hist[-1][1] - 0.05


MAX_RESETS_PER_DAY = 3


def counter_like(resets: list[datetime], now: datetime) -> bool:
    """Verhält sich die Quelle wie ein Zähler? Ein Tageszähler setzt 1x pro Tag zurück,
    eine Stunden- oder Minutensumme dagegen laufend – daraus darf keine Rate abgeleitet werden."""
    return sum(1 for t in resets if now - t <= timedelta(hours=24)) <= MAX_RESETS_PER_DAY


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


def recent_rate(
    hist: list[tuple[datetime, float]],
    now: datetime,
    total: float,
    window_min: float = 30.0,
    min_span_min: float = 10.0,
    min_mm: float = 0.05,
) -> float | None:
    """Mittlere Regenrate (mm/h) aus dem Regenzähler der letzten ~30 min.

    Für Stationen, die nur einen Zähler (mm), aber keine Regenrate liefern.
    None, wenn noch kein ausreichend alter Messpunkt vorliegt. Die Spanne wird mit
    mindestens 20 min gerechnet, damit ein einzelner Kippschritt die Rate nicht überschätzt.
    """
    base = [
        (t, v) for t, v in hist
        if min_span_min <= (now - t).total_seconds() / 60.0 <= window_min + MIN_SPACING.total_seconds() / 60.0
    ]
    if not base:
        return None
    t0, v0 = min(base, key=lambda x: x[0])
    diff = total - v0
    if diff < min_mm:
        return 0.0
    span_h = max((now - t0).total_seconds() / 60.0, 20.0) / 60.0
    return diff / span_h
