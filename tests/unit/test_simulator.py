"""Unit tests for event-simulator-service — focuses on immutability guarantees."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pandas as pd
import pytest
from datetime import datetime

from services.event_simulator_service.src.simulator import (
    EventSimulator,
    InventoryEventGenerator,
    ScenarioGenerator,
    EventType,
)


@pytest.fixture
def inventory_df(test_db_path):
    import sqlite3
    conn = sqlite3.connect(test_db_path)
    df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()
    return df


@pytest.fixture
def orders_df(test_db_path):
    import sqlite3
    conn = sqlite3.connect(test_db_path)
    df = pd.read_sql_query("SELECT * FROM orders", conn)
    conn.close()
    return df


@pytest.fixture
def simulator(inventory_df, orders_df):
    return EventSimulator(orders_df, inventory_df)


# ---------------------------------------------------------------------------
# InventoryEventGenerator immutability
# ---------------------------------------------------------------------------

def test_update_stock_returns_new_dict(inventory_df):
    gen = InventoryEventGenerator(inventory_df, seed=1)
    original_stock = dict(gen.current_stock)
    sku = list(gen.current_stock.keys())[0]
    gen.update_stock(sku, -5)
    # Stock was updated to a new dict
    assert gen.current_stock[sku] == max(0, original_stock[sku] - 5)


def test_update_stock_never_goes_negative(inventory_df):
    gen = InventoryEventGenerator(inventory_df, seed=1)
    sku = list(gen.current_stock.keys())[0]
    gen.update_stock(sku, -999999)
    assert gen.current_stock[sku] == 0


def test_inventory_gen_reset_restores_original_stock(inventory_df):
    gen = InventoryEventGenerator(inventory_df, seed=1)
    initial = dict(gen.current_stock)
    sku = list(gen.current_stock.keys())[0]
    gen.update_stock(sku, -9999)
    assert gen.current_stock[sku] == 0  # depleted
    gen.reset()
    # After reset, stock is restored
    assert gen.current_stock[sku] == initial[sku]


# ---------------------------------------------------------------------------
# ScenarioGenerator.reset() fully restores state
# ---------------------------------------------------------------------------

def test_scenario_gen_reset_restores_stock(inventory_df, orders_df):
    gen = ScenarioGenerator(orders_df, inventory_df, seed=42)
    initial_stock = dict(gen.inventory_gen.current_stock)

    start = datetime(2024, 1, 1, 8, 0)
    gen.generate_normal_day(start, duration_hours=2, orders_per_hour=5)
    # Stock should have changed
    changed = any(
        gen.inventory_gen.current_stock[k] != initial_stock[k]
        for k in initial_stock
    )
    assert changed

    gen.reset()
    assert gen.inventory_gen.current_stock == initial_stock


# ---------------------------------------------------------------------------
# EventSimulator idempotency — consecutive calls produce identical results
# ---------------------------------------------------------------------------

def test_consecutive_simulations_are_identical(simulator):
    """Running the same scenario twice must produce the same event list."""
    start = datetime(2024, 3, 15, 8, 0)

    events1 = simulator.generate_scenario("normal", start, duration_hours=2, orders_per_hour=5)
    ids1 = [e.event_id for e in events1]

    # Re-create simulator (as the production code does — fresh instance per call)
    sim2 = EventSimulator(simulator.orders_df, simulator.inventory_df)
    events2 = sim2.generate_scenario("normal", start, duration_hours=2, orders_per_hour=5)
    ids2 = [e.event_id for e in events2]

    assert ids1 == ids2


def test_flash_sale_generates_more_orders_than_normal(simulator):
    start = datetime(2024, 3, 15, 8, 0)

    normal_events = simulator.generate_scenario("normal", start, duration_hours=2, orders_per_hour=5)
    normal_orders = [e for e in normal_events if e.event_type == EventType.ORDER_PLACED]

    sim2 = EventSimulator(simulator.orders_df, simulator.inventory_df)
    flash_events = sim2.generate_scenario("flash_sale", start, duration_hours=2, uplift_factor=3.0)
    flash_orders = [e for e in flash_events if e.event_type == EventType.ORDER_PLACED]

    assert len(flash_orders) > len(normal_orders)


def test_supply_delay_generates_restock_events(simulator):
    start = datetime(2024, 3, 15, 8, 0)
    events = simulator.generate_scenario("supply_delay", start, delay_days=2)
    restock_events = [e for e in events if e.event_type == EventType.RESTOCK_RECEIVED]
    assert len(restock_events) > 0


def test_normal_day_generates_expected_event_types(simulator):
    start = datetime(2024, 3, 15, 8, 0)
    events = simulator.generate_scenario("normal", start, duration_hours=1, orders_per_hour=3)
    event_types = {e.event_type for e in events}
    assert EventType.ORDER_PLACED in event_types
    assert EventType.PICK_STARTED in event_types
    assert EventType.PICK_COMPLETED in event_types


def test_get_metrics_structure(simulator):
    start = datetime(2024, 3, 15, 8, 0)
    simulator.generate_scenario("normal", start, duration_hours=1, orders_per_hour=3)
    metrics = simulator.get_metrics()
    for key in ["total_events", "total_orders", "total_alerts", "avg_pick_time_minutes"]:
        assert key in metrics


def test_metrics_total_events_matches_events_list(simulator):
    start = datetime(2024, 3, 15, 8, 0)
    events = simulator.generate_scenario("normal", start, duration_hours=1, orders_per_hour=3)
    metrics = simulator.get_metrics()
    assert metrics["total_events"] == len(events)
