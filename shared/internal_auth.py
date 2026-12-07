"""Shared internal-service authentication for downstream services.

The gateway forwards X-Internal-Key on every proxied request. When
INTERNAL_SERVICE_KEY is configured, downstream services reject any request
that does not present it, so publishing their ports cannot bypass the
gateway's API-key auth and rate limiting. Unset = auth disabled (local dev).
"""
import hmac
import os

from fastapi import HTTPException, Request

INTERNAL_SERVICE_KEY: str = os.getenv("INTERNAL_SERVICE_KEY", "")


async def verify_internal_key(request: Request) -> None:
    """FastAPI dependency — validates the gateway's X-Internal-Key header."""
    if not INTERNAL_SERVICE_KEY:
        return
    presented = request.headers.get("X-Internal-Key", "")
    if not hmac.compare_digest(presented, INTERNAL_SERVICE_KEY):
        raise HTTPException(status_code=401, detail="Invalid internal service key")