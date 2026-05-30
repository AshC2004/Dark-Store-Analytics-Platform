"""API key authentication and internal service key validation for the gateway."""
import os
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

_API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)

# Comma-separated list of valid API keys, e.g. "key1,key2"
_API_KEYS: set[str] = set(
    k.strip() for k in os.getenv("API_KEYS", "").split(",") if k.strip()
)

# Shared secret used by the gateway when calling downstream services
INTERNAL_SERVICE_KEY: str = os.getenv("INTERNAL_SERVICE_KEY", "")

# Set to "false" to disable auth entirely (useful during initial rollout)
_AUTH_ENABLED: bool = os.getenv("AUTH_ENABLED", "true").lower() != "false"


def verify_api_key(api_key: str = Security(_API_KEY_HEADER)) -> str:
    """FastAPI dependency — validates X-API-Key header on external endpoints."""
    if not _AUTH_ENABLED:
        return "unauthenticated"
    if not _API_KEYS:
        # No keys configured → warn but allow (avoids hard-locking misconfigured deploys)
        return "unconfigured"
    if api_key and api_key in _API_KEYS:
        return api_key
    raise HTTPException(status_code=401, detail="Invalid or missing API key")
