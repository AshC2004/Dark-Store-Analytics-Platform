"""Integration tests for route-optimizer-service API."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest
from fastapi.testclient import TestClient
from services.route_optimizer_service.src.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_optimize_route_200(client):
    r = client.post("/api/v1/routes/optimize", json={
        "pick_list": ["A01-1", "B02-2", "C03-3"],
        "method": "nn+2opt",
    })
    assert r.status_code == 200
    data = r.json()
    assert "route" in data
    assert data["route"][0] == "ENTRANCE"
    assert data["route"][-1] == "PACKING"


def test_optimize_route_empty_list(client):
    r = client.post("/api/v1/routes/optimize", json={
        "pick_list": [],
        "method": "nn",
    })
    assert r.status_code == 200
    assert r.json()["distance"] == 0


def test_batch_route_200(client):
    r = client.post("/api/v1/routes/batch", json={
        "orders_pick_lists": [["A01-1", "B02-2"], ["C03-3"]],
        "picker_capacity": 5,
    })
    assert r.status_code == 200
    data = r.json()
    assert "batches" in data
    assert data["total_batches"] >= 1


def test_response_matches_shared_model(client):
    r = client.post("/api/v1/routes/optimize", json={
        "pick_list": ["A01-1"],
        "method": "nn",
    })
    data = r.json()
    for field in ["route", "coordinates", "distance", "naive_distance",
                  "estimated_time_minutes", "improvement_percent", "num_stops"]:
        assert field in data
