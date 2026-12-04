"""Abruf der Anbieter-APIs (aiohttp). Parser liegen in fusion/providers.py."""
from __future__ import annotations

import asyncio
import logging
from datetime import date, timedelta
from typing import Any

import aiohttp

from .const import VERSION
from .fusion.models import HourPoint
from .fusion.providers import (
    BRIGHTSKY_URL,
    METNO_URL,
    OPEN_METEO_MODELS,
    OPEN_METEO_URL,
    open_meteo_params,
    parse_brightsky,
    parse_metno,
    parse_open_meteo,
)

_LOGGER = logging.getLogger(__name__)
TIMEOUT = aiohttp.ClientTimeout(total=25)


class ProviderError(Exception):
    """Abruf oder Auswertung fehlgeschlagen."""


async def _get_json(
    session: aiohttp.ClientSession,
    url: str,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any] | None, dict[str, str]]:
    try:
        async with session.get(url, params=params, headers=headers, timeout=TIMEOUT) as resp:
            if resp.status == 304:
                return 304, None, dict(resp.headers)
            if resp.status >= 400:
                raise ProviderError(f"HTTP {resp.status} von {url}")
            return resp.status, await resp.json(content_type=None), dict(resp.headers)
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
        raise ProviderError(f"{url}: {err}") from err


async def fetch_open_meteo(
    session: aiohttp.ClientSession, key: str, lat: float, lon: float, elevation: float | None
) -> list[HourPoint]:
    if key not in OPEN_METEO_MODELS:
        raise ProviderError(f"Unbekannter Open-Meteo-Schlüssel {key}")
    params = open_meteo_params(lat, lon, elevation, OPEN_METEO_MODELS[key])
    _, data, _ = await _get_json(session, OPEN_METEO_URL, params)
    pts = parse_open_meteo(data or {})
    if not pts:
        raise ProviderError("Open-Meteo: keine Stundenwerte in der Antwort")
    return pts


def user_agent(contact: str) -> str:
    base = f"HomeAssistant-WeatherFusion/{VERSION}"
    return f"{base} {contact.strip()}" if contact and contact.strip() else base


async def fetch_metno(
    session: aiohttp.ClientSession,
    lat: float,
    lon: float,
    contact: str,
    last_modified: str | None,
) -> tuple[list[HourPoint] | None, str | None]:
    """Gibt (None, last_modified) zurück, wenn die Daten unverändert sind (HTTP 304)."""
    # MET Norway verlangt höchstens 4 Nachkommastellen und einen User-Agent mit Kontakt
    params = {"lat": f"{lat:.4f}", "lon": f"{lon:.4f}"}
    headers = {"User-Agent": user_agent(contact)}
    if last_modified:
        headers["If-Modified-Since"] = last_modified
    status, data, resp_headers = await _get_json(session, METNO_URL, params, headers)
    lm = resp_headers.get("Last-Modified") or last_modified
    if status == 304:
        return None, lm
    pts = parse_metno(data or {})
    if not pts:
        raise ProviderError("MET Norway: keine Zeitreihe in der Antwort")
    return pts, lm


async def fetch_brightsky(
    session: aiohttp.ClientSession, lat: float, lon: float, today: date
) -> list[HourPoint]:
    params = {
        "lat": f"{lat:.4f}",
        "lon": f"{lon:.4f}",
        "date": (today - timedelta(days=1)).isoformat(),
        "last_date": (today + timedelta(days=8)).isoformat(),
    }
    _, data, _ = await _get_json(session, BRIGHTSKY_URL, params)
    pts = parse_brightsky(data or {})
    if not pts:
        raise ProviderError("Bright Sky: keine Wetterdaten in der Antwort")
    return pts
