"""Unit tests for data-service DataProcessor."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import pytest
from services.data_service.src.database import Database, DataProcessor


@pytest.fixture
def processor(test_db_path):
    db = Database(test_db_path)
    proc = DataProcessor(db)
    proc.load_data()
    return proc


# ---------------------------------------------------------------------------
# get_summary_kpis
# ---------------------------------------------------------------------------

def test_kpis_returns_expected_keys(processor):
    kpis = processor.get_summary_kpis()
    expected = {
        "total_orders_today", "total_orders_all", "on_time_rate",
        "backlog", "avg_fulfillment_minutes", "total_revenue", "revenue_today",
        "low_stock_count", "total_skus", "stock_health_rate",
        "active_alerts", "critical_alerts",
    }
    assert expected.issubset(kpis.keys())


def test_kpis_on_time_rate_is_percentage(processor):
    """on_time_rate must be in [0, 100], not [0, 1]."""
    kpis = processor.get_summary_kpis()
    assert 0.0 <= kpis["on_time_rate"] <= 100.0


def test_kpis_stock_health_rate_is_percentage(processor):
    kpis = processor.get_summary_kpis()
    assert 0.0 <= kpis["stock_health_rate"] <= 100.0


def test_kpis_total_skus_matches_inventory(processor):
    kpis = processor.get_summary_kpis()
    assert kpis["total_skus"] == len(processor.inventory_df)


def test_kpis_does_not_mutate_dataframes(processor):
    """Calling get_summary_kpis twice should return the same result."""
    first = processor.get_summary_kpis()
    second = processor.get_summary_kpis()
    assert first == second


# ---------------------------------------------------------------------------
# get_orders
# ---------------------------------------------------------------------------

def test_get_orders_returns_list(processor):
    orders = processor.get_orders(limit=5)
    assert isinstance(orders, list)
    assert len(orders) <= 5


def test_get_orders_pagination(processor):
    all_orders = processor.get_orders(limit=50)
    page1 = processor.get_orders(limit=10, offset=0)
    page2 = processor.get_orders(limit=10, offset=10)
    assert page1[0]["order_id"] != page2[0]["order_id"]
    assert len(all_orders) == len(processor.orders_df)


def test_get_orders_structure(processor):
    orders = processor.get_orders(limit=1)
    assert len(orders) == 1
    order = orders[0]
    for key in ["order_id", "status", "num_items", "total_value", "is_delayed"]:
        assert key in order


# ---------------------------------------------------------------------------
# get_inventory
# ---------------------------------------------------------------------------

def test_get_inventory_health_status(processor):
    items = processor.get_inventory(limit=20)
    statuses = {item["health_status"] for item in items}
    assert statuses.issubset({"Healthy", "Low", "Critical"})


def test_get_inventory_all_skus_present(processor):
    items = processor.get_inventory(limit=100)
    assert len(items) == len(processor.inventory_df)


# ---------------------------------------------------------------------------
# get_low_stock_items
# ---------------------------------------------------------------------------

def test_low_stock_items_all_below_threshold(processor):
    items = processor.get_low_stock_items()
    for item in items:
        assert item["current_stock"] < item["reorder_threshold"]


def test_low_stock_items_sorted_ascending(processor):
    items = processor.get_low_stock_items()
    pcts = [item["stock_percentage"] for item in items]
    assert pcts == sorted(pcts)


# ---------------------------------------------------------------------------
# get_active_alerts
# ---------------------------------------------------------------------------

def test_active_alerts_all_open(processor):
    alerts = processor.get_active_alerts()
    for alert in alerts:
        assert alert["status"] == "Open"


def test_active_alerts_severity_ordering(processor):
    alerts = processor.get_active_alerts()
    severity_rank = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    ranks = [severity_rank.get(a["severity"], 99) for a in alerts]
    assert ranks == sorted(ranks)


# ---------------------------------------------------------------------------
# get_staff_performance
# ---------------------------------------------------------------------------

def test_staff_performance_returns_list(processor):
    staff = processor.get_staff_performance()
    assert isinstance(staff, list)
    assert len(staff) > 0


def test_staff_performance_has_required_fields(processor):
    staff = processor.get_staff_performance()
    for member in staff:
        for key in ["staff_id", "orders_completed", "avg_fulfillment_time", "delay_rate"]:
            assert key in member


# ---------------------------------------------------------------------------
# TTL refresh
# ---------------------------------------------------------------------------

def test_get_processor_returns_fresh_data(test_db_path):
    """Two calls to get_processor with a forced TTL=0 give independent snapshots."""
    import services.data_service.src.database as db_module
    import time

    # Reset module state
    db_module._snapshot = None
    db_module._loaded_at = 0.0
    db_module._TTL_SECONDS = 0.0  # force refresh on every call

    # Patch DB_PATH to point at test DB
    original_env = os.environ.get("DB_PATH")
    os.environ["DB_PATH"] = test_db_path

    proc1 = db_module.get_processor()
    proc2 = db_module.get_processor()

    # Should be different instances
    assert proc1 is not proc2

    # Restore
    db_module._TTL_SECONDS = 60.0
    db_module._snapshot = None
    db_module._loaded_at = 0.0
    if original_env is None:
        os.environ.pop("DB_PATH", None)
    else:
        os.environ["DB_PATH"] = original_env
