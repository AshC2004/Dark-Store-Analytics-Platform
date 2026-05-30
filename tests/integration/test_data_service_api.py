"""Integration tests for data-service API endpoints."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(test_db_path, monkeypatch):
    """TestClient for data-service with test database."""
    import services.data_service.src.database as db_module
    monkeypatch.setenv("DB_PATH", test_db_path)
    # Force TTL reset
    db_module._snapshot = None
    db_module._loaded_at = 0.0

    from services.data_service.src.main import app
    return TestClient(app)


def test_health_returns_200(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_get_kpis_200(client):
    r = client.get("/api/v1/data/kpis")
    assert r.status_code == 200
    data = r.json()
    assert "on_time_rate" in data
    assert 0 <= data["on_time_rate"] <= 100


def test_get_orders_200(client):
    r = client.get("/api/v1/data/orders?limit=5")
    assert r.status_code == 200
    data = r.json()
    assert "orders" in data
    assert len(data["orders"]) <= 5


def test_get_orders_pagination(client):
    page1 = client.get("/api/v1/data/orders?limit=3&offset=0").json()
    page2 = client.get("/api/v1/data/orders?limit=3&offset=3").json()
    ids1 = [o["order_id"] for o in page1["orders"]]
    ids2 = [o["order_id"] for o in page2["orders"]]
    assert not set(ids1).intersection(ids2)


def test_get_inventory_200(client):
    r = client.get("/api/v1/data/inventory?limit=5")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert len(data["items"]) <= 5


def test_get_low_stock_200(client):
    r = client.get("/api/v1/data/inventory/low-stock")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data


def test_get_alerts_200(client):
    r = client.get("/api/v1/data/alerts")
    assert r.status_code == 200
    data = r.json()
    assert "alerts" in data


def test_get_staff_performance_200(client):
    r = client.get("/api/v1/data/staff/performance")
    assert r.status_code == 200
    data = r.json()
    assert "staff" in data


def test_internal_orders_200(client):
    r = client.get("/api/v1/internal/orders")
    assert r.status_code == 200
    assert "orders" in r.json()


def test_internal_inventory_200(client):
    r = client.get("/api/v1/internal/inventory")
    assert r.status_code == 200
    assert "items" in r.json()
