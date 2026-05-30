"""Unit tests for affinity-analyzer-service."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import sqlite3
import pandas as pd
import pytest

from services.affinity_analyzer_service.src.analyzer import AffinityAnalyzer


@pytest.fixture
def analyzer(test_db_path):
    conn = sqlite3.connect(test_db_path)
    orders_df = pd.read_sql_query("SELECT order_id, items FROM orders", conn)
    inventory_df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()
    return AffinityAnalyzer(orders_df, inventory_df)


def test_top_pairs_returns_list(analyzer):
    pairs = analyzer.get_top_pairs(top_n=10, min_lift=1.0)
    assert isinstance(pairs, list)


def test_top_pairs_respects_top_n(analyzer):
    pairs = analyzer.get_top_pairs(top_n=5, min_lift=0.5)
    assert len(pairs) <= 5


def test_top_pairs_lift_above_min(analyzer):
    min_lift = 1.0
    pairs = analyzer.get_top_pairs(top_n=20, min_lift=min_lift)
    for pair in pairs:
        assert pair["lift"] >= min_lift


def test_top_pairs_have_required_fields(analyzer):
    pairs = analyzer.get_top_pairs(top_n=5, min_lift=0.5)
    if pairs:
        for key in ["sku_a", "sku_b", "lift", "affinity_score", "co_occurrences"]:
            assert key in pairs[0]


def test_min_support_filters_rare_pairs(analyzer):
    all_pairs = analyzer.compute_co_occurrence(min_support=1)
    rare_pairs = analyzer.compute_co_occurrence(min_support=100)
    assert len(all_pairs) >= len(rare_pairs)


def test_colocation_recommendations_returns_list(analyzer):
    recs = analyzer.get_colocation_recommendations(distance_threshold=50)
    assert isinstance(recs, list)


def test_colocation_recommendations_max_10(analyzer):
    recs = analyzer.get_colocation_recommendations(distance_threshold=1)
    assert len(recs) <= 10


def test_colocation_recommendation_fields(analyzer):
    recs = analyzer.get_colocation_recommendations(distance_threshold=50)
    for rec in recs:
        for key in ["sku_a", "sku_b", "recommendation", "priority"]:
            assert key in rec


def test_analyzer_is_stateless(analyzer):
    """Calling get_top_pairs twice with same args yields same results."""
    first = analyzer.get_top_pairs(top_n=10, min_lift=1.0)
    second = analyzer.get_top_pairs(top_n=10, min_lift=1.0)
    assert [p["sku_a"] for p in first] == [p["sku_a"] for p in second]
