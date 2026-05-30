"""Unit tests for route-optimizer-service."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest
from services.route_optimizer_service.src.optimizer import RouteOptimizer, WarehouseLayout


@pytest.fixture
def optimizer():
    return RouteOptimizer()


def test_empty_pick_list_returns_zero_distance(optimizer):
    result = optimizer.optimize_route([])
    assert result["distance"] == 0
    assert result["num_stops"] == 0
    assert result["route"] == []


def test_route_includes_entrance_and_packing(optimizer):
    result = optimizer.optimize_route(["A01-1", "B02-2"])
    assert result["route"][0] == "ENTRANCE"
    assert result["route"][-1] == "PACKING"


def test_all_locations_in_route(optimizer):
    pick_list = ["A01-1", "B02-2", "C03-3"]
    result = optimizer.optimize_route(pick_list)
    for loc in pick_list:
        assert loc in result["route"]


def test_num_stops_matches_pick_list(optimizer):
    pick_list = ["A01-1", "B02-2", "C03-3", "D04-4"]
    result = optimizer.optimize_route(pick_list)
    assert result["num_stops"] == len(pick_list)


def test_optimized_distance_not_worse_than_naive(optimizer):
    pick_list = ["Z20-5", "A01-1", "M10-3", "B05-2", "F15-4"]
    result = optimizer.optimize_route(pick_list, method="nn+2opt")
    assert result["distance"] <= result["naive_distance"] + 0.01  # small float tolerance


def test_improvement_percent_non_negative(optimizer):
    pick_list = ["A01-1", "Z20-5", "M10-3"]
    result = optimizer.optimize_route(pick_list)
    assert result["improvement_percent"] >= 0


def test_coordinates_match_route_length(optimizer):
    pick_list = ["A01-1", "B02-2"]
    result = optimizer.optimize_route(pick_list)
    assert len(result["coordinates"]) == len(result["route"])


def test_batch_route_respects_picker_capacity(optimizer):
    orders = [["A01-1", "B02-2", "C03-3"], ["D04-4", "E05-5"]]
    batches = optimizer.batch_route(orders, picker_capacity=3)
    assert len(batches) >= 1
    # No single batch exceeds capacity
    for batch in batches:
        assert batch["num_stops"] <= 3


def test_nearest_neighbor_visits_all_locations(optimizer):
    locations = ["A01-1", "B02-2", "C03-3", "D04-4"]
    route = optimizer.nearest_neighbor("ENTRANCE", locations)
    assert sorted(route) == sorted(locations)


def test_warehouse_distance_is_non_negative(optimizer):
    d = optimizer.warehouse.distance("A01-1", "Z20-5")
    assert d >= 0


def test_warehouse_distance_same_location_is_zero(optimizer):
    assert optimizer.warehouse.distance("A01-1", "A01-1") == 0
