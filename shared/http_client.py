"""Shared async HTTP client for service-to-service communication."""
import os
import time
import httpx
import pandas as pd
from typing import Optional


_DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://localhost:8001")
_TTL_SECONDS = 60.0

# Per-endpoint cache: {url: (dataframe_or_list, loaded_at)}
_cache: dict = {}


async def fetch_json(path: str, service_url: Optional[str] = None) -> dict:
    """Fetch JSON from a service endpoint with a 30s timeout."""
    base = service_url or _DATA_SERVICE_URL
    url = f"{base}{path}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()


async def fetch_orders_df() -> pd.DataFrame:
    """Return orders DataFrame, refreshed from data-service every TTL_SECONDS."""
    return await _cached_df("/api/v1/internal/orders", "orders")


async def fetch_inventory_df() -> pd.DataFrame:
    """Return inventory DataFrame, refreshed from data-service every TTL_SECONDS."""
    return await _cached_df("/api/v1/internal/inventory", "items")


async def _cached_df(path: str, key: str) -> pd.DataFrame:
    """Return a cached DataFrame for the given path, refreshing on TTL expiry."""
    now = time.monotonic()
    cache_key = path
    if cache_key in _cache:
        df, loaded_at = _cache[cache_key]
        if (now - loaded_at) < _TTL_SECONDS:
            return df

    data = await fetch_json(path)
    df = pd.DataFrame(data[key])
    _cache[cache_key] = (df, now)
    return df
