"""Unit tests for anomaly-detector-service."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import sqlite3
import pandas as pd
import pytest

from services.anomaly_detector_service.src.detector import AnomalyDetector


@pytest.fixture
def detector(test_db_path):
    conn = sqlite3.connect(test_db_path)
    orders_df = pd.read_sql_query("SELECT * FROM orders", conn)
    inventory_df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()
    return AnomalyDetector(orders_df, inventory_df)


def test_order_anomalies_returns_list(detector):
    anomalies = detector.detect_order_fulfillment_anomalies(contamination=0.1)
    assert isinstance(anomalies, list)


def test_order_anomalies_all_flagged(detector):
    anomalies = detector.detect_order_fulfillment_anomalies(contamination=0.1)
    for a in anomalies:
        assert a["is_anomaly"] is True


def test_order_anomalies_have_required_fields(detector):
    anomalies = detector.detect_order_fulfillment_anomalies(contamination=0.1)
    if anomalies:
        for key in ["order_id", "anomaly_type", "reason", "anomaly_score"]:
            assert key in anomalies[0]


def test_higher_contamination_yields_more_anomalies(detector):
    low = detector.detect_order_fulfillment_anomalies(contamination=0.05)
    high = detector.detect_order_fulfillment_anomalies(contamination=0.15)
    assert len(high) >= len(low)


def test_inventory_anomalies_returns_list(detector):
    anomalies = detector.detect_inventory_anomalies()
    assert isinstance(anomalies, list)


def test_inventory_anomalies_have_required_fields(detector):
    anomalies = detector.detect_inventory_anomalies()
    for a in anomalies:
        for key in ["sku_id", "anomaly_type", "reason", "stock_zscore"]:
            assert key in a


def test_staff_anomalies_returns_list(detector):
    anomalies = detector.detect_staff_performance_anomalies()
    assert isinstance(anomalies, list)


def test_staff_anomalies_excludes_unassigned(detector):
    anomalies = detector.detect_staff_performance_anomalies()
    for a in anomalies:
        assert a["staff_id"] != "UNASSIGNED"


def test_detector_is_stateless_across_calls(detector):
    """Calling the same method twice should return the same results."""
    first = detector.detect_order_fulfillment_anomalies(contamination=0.1)
    second = detector.detect_order_fulfillment_anomalies(contamination=0.1)
    assert [a["order_id"] for a in first] == [a["order_id"] for a in second]
