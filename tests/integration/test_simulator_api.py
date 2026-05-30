"""Integration tests for event-simulator-service API."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(test_db_path, monkeypatch):
    monkeypatch.setenv("DATA_SERVICE_URL", "")  # use SQLite fallback
    # Patch DB_PATH to test DB
    import services.event_simulator_service.src.simulator as sim_mod
    sim_mod.DB_PATH = test_db_path
    sim_mod._cached_orders_df = None
    sim_mod._cached_inventory_df = None
    sim_mod._data_loaded_at = 0.0

    from services.event_simulator_service.src.main import app
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_normal_scenario(client):
    r = client.post("/api/v1/simulate/scenario", json={
        "scenario_type": "normal",
        "duration_hours": 1,
        "orders_per_hour": 3,
    })
    assert r.status_code == 200
    data = r.json()
    assert data["scenario_type"] == "normal"
    assert len(data["events"]) > 0
    assert "total_events" in data["metrics"]


def test_flash_sale_scenario(client):
    r = client.post("/api/v1/simulate/scenario", json={
        "scenario_type": "flash_sale",
        "duration_hours": 1,
        "uplift_factor": 2.0,
    })
    assert r.status_code == 200


def test_supply_delay_scenario(client):
    r = client.post("/api/v1/simulate/scenario", json={
        "scenario_type": "supply_delay",
        "delay_days": 2,
    })
    assert r.status_code == 200


def test_invalid_scenario_type_rejected(client):
    r = client.post("/api/v1/simulate/scenario", json={
        "scenario_type": "invalid_type",
    })
    assert r.status_code == 422  # Pydantic validation error for enum


def test_consecutive_identical_scenarios(client):
    """Two identical requests must produce the same event count."""
    payload = {"scenario_type": "normal", "duration_hours": 1, "orders_per_hour": 5}
    r1 = client.post("/api/v1/simulate/scenario", json=payload)
    r2 = client.post("/api/v1/simulate/scenario", json=payload)
    assert r1.status_code == 200
    assert r2.status_code == 200
    # Fresh simulator per call → same count
    assert r1.json()["metrics"]["total_events"] == r2.json()["metrics"]["total_events"]
