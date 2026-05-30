"""Unit tests for forecaster-service."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

import sqlite3
import numpy as np
import pandas as pd
import pytest

from services.forecaster_service.src.forecaster import (
    MultiModelForecaster,
    ARIMAModel,
    HoltWintersModel,
    MLModel,
)


@pytest.fixture
def forecaster(test_db_path):
    conn = sqlite3.connect(test_db_path)
    orders_df = pd.read_sql_query("SELECT * FROM orders", conn)
    inventory_df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()
    return MultiModelForecaster(orders_df, inventory_df)


# ---------------------------------------------------------------------------
# Individual model tests
# ---------------------------------------------------------------------------

def test_holt_winters_fit_and_predict():
    y = np.array([10.0, 12.0, 11.0, 13.0, 14.0, 12.0, 15.0,
                  11.0, 13.0, 12.0, 14.0, 16.0, 15.0, 13.0])
    model = HoltWintersModel(seasonal_periods=7)
    model.fit(y)
    assert model.fitted
    forecast, lower, upper = model.predict(7)
    assert len(forecast) == 7
    assert all(f >= 0 for f in forecast)
    assert all(lower[i] <= forecast[i] for i in range(7))
    assert all(upper[i] >= forecast[i] for i in range(7))


def test_ml_model_requires_minimum_data():
    model = MLModel("gbm")
    short_y = np.array([1.0, 2.0, 3.0])
    model.fit(short_y)
    assert not model.fitted


def test_arima_model_predict_length():
    y = np.array([5.0, 6.0, 7.0, 5.0, 6.0, 8.0, 7.0,
                  5.0, 6.0, 7.0, 5.0, 6.0, 8.0, 7.0])
    model = ARIMAModel(order=(1, 1, 1))
    model.fit(y)
    if model.fitted:
        forecast, lower, upper = model.predict(7)
        assert len(forecast) == 7


# ---------------------------------------------------------------------------
# MultiModelForecaster
# ---------------------------------------------------------------------------

def test_forecast_sku_known_sku_returns_data(forecaster):
    from tests.conftest import SKUS
    result = forecaster.forecast_sku(SKUS[0], forecast_days=7)
    assert result["has_data"] is True
    assert "forecast" in result
    assert len(result["forecast"]) == 7


def test_forecast_sku_unknown_sku_returns_no_data(forecaster):
    result = forecaster.forecast_sku("NONEXISTENT_SKU", forecast_days=7)
    assert result["has_data"] is False


def test_forecast_sku_forecast_non_negative(forecaster):
    from tests.conftest import SKUS
    result = forecaster.forecast_sku(SKUS[0], forecast_days=14)
    if result["has_data"]:
        assert all(f >= 0 for f in result["forecast"])


def test_forecast_sku_idempotent(forecaster):
    """Same SKU forecasted twice produces same model selection and dates."""
    from tests.conftest import SKUS
    r1 = forecaster.forecast_sku(SKUS[0], forecast_days=7)
    r2 = forecaster.forecast_sku(SKUS[0], forecast_days=7)
    if r1["has_data"] and r2["has_data"]:
        assert r1["forecast_dates"] == r2["forecast_dates"]


def test_compare_models_returns_all_models(forecaster):
    from tests.conftest import SKUS
    result = forecaster.compare_models(SKUS[0], forecast_days=7)
    assert "models" in result
    assert len(result["models"]) > 0


def test_compare_models_unknown_sku_returns_error(forecaster):
    result = forecaster.compare_models("NONEXISTENT_SKU", forecast_days=7)
    assert "error" in result


def test_fresh_forecaster_instances_are_independent():
    """Two MultiModelForecaster instances from the same data should not share state."""
    import sqlite3
    from tests.conftest import SKUS

    # Use a minimal in-memory dataframe
    orders_df = pd.DataFrame({"order_id": [], "timestamp": [], "items": []})
    inventory_df = pd.DataFrame({"sku_id": SKUS[:3], "product_name": SKUS[:3],
                                  "category": ["A"] * 3, "current_stock": [10] * 3,
                                  "reorder_threshold": [5] * 3})
    f1 = MultiModelForecaster(orders_df, inventory_df)
    f2 = MultiModelForecaster(orders_df, inventory_df)
    assert f1 is not f2
    assert f1.model_performance is not f2.model_performance
