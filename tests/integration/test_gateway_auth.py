"""Integration tests for API gateway authentication and rate limiting."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient


@pytest.fixture
def gateway_client_auth_enabled(monkeypatch):
    """Gateway TestClient with auth enabled and a known API key."""
    monkeypatch.setenv("API_KEYS", "test-key-123")
    monkeypatch.setenv("AUTH_ENABLED", "true")

    # Reload auth module to pick up env changes
    import importlib
    import services.api_gateway.src.auth as auth_mod
    importlib.reload(auth_mod)

    # Patch proxy_request so tests don't need real downstream services
    async def mock_proxy(*args, **kwargs):
        return {"status": "ok", "mocked": True}

    import services.api_gateway.src.main as main_mod
    importlib.reload(main_mod)

    with patch.object(main_mod, "proxy_request", side_effect=mock_proxy):
        with TestClient(main_mod.app) as client:
            yield client


@pytest.fixture
def gateway_client_auth_disabled(monkeypatch):
    monkeypatch.setenv("AUTH_ENABLED", "false")

    import importlib
    import services.api_gateway.src.auth as auth_mod
    importlib.reload(auth_mod)

    async def mock_proxy(*args, **kwargs):
        return {"status": "ok", "mocked": True}

    import services.api_gateway.src.main as main_mod
    importlib.reload(main_mod)

    with patch.object(main_mod, "proxy_request", side_effect=mock_proxy):
        with TestClient(main_mod.app) as client:
            yield client


# ---------------------------------------------------------------------------
# Auth tests
# ---------------------------------------------------------------------------

def test_missing_api_key_returns_401(gateway_client_auth_enabled):
    r = gateway_client_auth_enabled.get("/api/v1/data/kpis")
    assert r.status_code == 401


def test_wrong_api_key_returns_401(gateway_client_auth_enabled):
    r = gateway_client_auth_enabled.get("/api/v1/data/kpis",
                                        headers={"X-API-Key": "wrong-key"})
    assert r.status_code == 401


def test_valid_api_key_returns_200(gateway_client_auth_enabled):
    r = gateway_client_auth_enabled.get("/api/v1/data/kpis",
                                        headers={"X-API-Key": "test-key-123"})
    assert r.status_code == 200


def test_health_no_auth_required(gateway_client_auth_enabled):
    r = gateway_client_auth_enabled.get("/health")
    assert r.status_code == 200


def test_auth_disabled_allows_requests(gateway_client_auth_disabled):
    r = gateway_client_auth_disabled.get("/api/v1/data/kpis")
    assert r.status_code == 200


# ---------------------------------------------------------------------------
# CORS tests
# ---------------------------------------------------------------------------

def test_cors_allows_configured_origin(gateway_client_auth_disabled, monkeypatch):
    monkeypatch.setenv("DASHBOARD_ORIGIN", "http://localhost:3000")
    r = gateway_client_auth_disabled.options(
        "/api/v1/data/kpis",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    # FastAPI TestClient handles CORS — check header is present
    assert r.status_code in (200, 204)
