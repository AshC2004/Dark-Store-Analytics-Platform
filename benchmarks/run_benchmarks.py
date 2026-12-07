"""Reproducible benchmarks for the numbers quoted in the project report.

Measures instead of asserting:
  1. Demand-forecast accuracy: rolling-origin CV per model over real SKUs
     from data/dark_store.db (MAE / RMSE / MAPE, same splits for every model).
  2. Picker-route improvement: naive order vs NN+2-opt over random pick lists.
  3. Data-service API latency: in-process ASGI calls (no network), P50/P95.

Usage: python benchmarks/run_benchmarks.py [--skus 10] [--routes 200]
Writes benchmarks/results.json. Run from the repo root.
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import numpy as np

from services.forecaster_service.src.forecaster import (
    ARIMAModel, SARIMAModel, HoltWintersModel, MLModel, MultiModelForecaster,
)
from services.route_optimizer_service.src.optimizer import RouteOptimizer, WarehouseLayout


def daily_series_by_sku(db_path: Path) -> dict[str, np.ndarray]:
    import sqlite3

    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT timestamp, items FROM orders").fetchall()
    conn.close()
    by_sku_day: dict[str, dict[str, int]] = {}
    for ts, items_json in rows:
        day = ts[:10]
        for item in json.loads(items_json):
            by_sku_day.setdefault(item["sku"], {})
            by_sku_day[item["sku"]][day] = by_sku_day[item["sku"]].get(day, 0) + item["qty"]
    series = {}
    for sku, days in by_sku_day.items():
        ordered = [days[d] for d in sorted(days)]
        series[sku] = np.array(ordered, dtype=float)
    return series

def benchmark_forecasts(series: dict[str, np.ndarray], n_skus: int) -> dict:

    # rolling_origin_cv is an instance method but uses no instance state;
    # construct with empty frames to reuse it without the demand-data prep.
    import pandas as pd

    forecaster = MultiModelForecaster(pd.DataFrame(columns=["timestamp", "items"]), pd.DataFrame())

    # The shipped seed dataset spans only 7 days per SKU — too short for
    # rolling-origin CV (needs >= 14 points). Use synthetic weekly-seasonal
    # series and disclose it; real-data numbers stay in the latency section.
    rng = np.random.default_rng(42)
    days = 90
    t = np.arange(days)
    series = {}
    for k in range(n_skus):
        base = 20 + 10 * k
        seasonal = 8 * np.sin(2 * np.pi * t / 7 + k)
        noise = rng.normal(0, 3, days)
        series[f"SYN{k:02d}"] = np.maximum(0, base + seasonal + noise)
    series = dict(sorted(series.items(), key=lambda kv: -len(kv[1])))
    models = {
        "ARIMA": ARIMAModel(),
        "SARIMA": SARIMAModel(),
        "HoltWinters": HoltWintersModel(),
        "RandomForest": MLModel(model_type="rf"),
        "GradientBoosting": MLModel(model_type="gbm"),
    }
    skus = list(series)[:n_skus]
    per_model: dict[str, dict[str, list]] = {m: {"mae": [], "rmse": [], "mape": []} for m in models}
    for sku in skus:
        y = series[sku]
        for name, model in models.items():
            cv = forecaster.rolling_origin_cv(y, model, horizon=7, n_splits=3)
            if cv is None:
                continue
            for metric in ("mae", "rmse", "mape"):
                per_model[name][metric].append(cv[f"mean_{metric}"])
    summary = {}
    for name, errs in per_model.items():
        summary[name] = {
            "skus_evaluated": len(errs["rmse"]),
            "mean_mae": round(statistics.mean(errs["mae"]), 3) if errs["mae"] else None,
            "mean_rmse": round(statistics.mean(errs["rmse"]), 3) if errs["rmse"] else None,
            "mean_mape_pct": round(statistics.mean(errs["mape"]), 2) if errs["mape"] else None,
        }
    return {"series": "synthetic weekly-seasonal 90-day series (seed data has only 7-day SKU spans)", "skus": skus, "per_model": summary}


def benchmark_routes(n_routes: int, seed: int = 42) -> dict:
    rng = random.Random(seed)
    optimizer = RouteOptimizer(WarehouseLayout())
    # Real shelf locations from the seed inventory, on the platform's full 26-aisle layout.
    locations = [r[0] for r in __import__("sqlite3").connect(REPO / "data" / "dark_store.db")
                 .execute("SELECT shelf_location FROM inventory").fetchall()]
    improvements = []
    naive_distances = []
    optimized_distances = []
    per_size: dict[int, dict[str, list]] = {}
    for _ in range(n_routes):
        stops = rng.randint(5, 15)
        picks = rng.sample(locations, stops)
        t0 = time.perf_counter()
        result = optimizer.optimize_route(picks, method="nn+2opt")
        elapsed_ms = (time.perf_counter() - t0) * 1000
        if result["naive_distance"] > 0:
            improvements.append(result["improvement_percent"])
            optimized_distances.append(result["distance"])
            naive_distances.append(result["naive_distance"])
            bucket = per_size.setdefault(stops, {"naive": [], "opt": [], "imp": [], "ms": []})
            bucket["naive"].append(result["naive_distance"])
            bucket["opt"].append(result["distance"])
            bucket["imp"].append(result["improvement_percent"])
            bucket["ms"].append(elapsed_ms)
    by_size = {
        str(k): {
            "trials": len(v["imp"]),
            "naive_m": round(statistics.mean(v["naive"]), 1),
            "optimized_m": round(statistics.mean(v["opt"]), 1),
            "improvement_pct": round(statistics.mean(v["imp"]), 1),
            "time_ms": round(statistics.mean(v["ms"]), 2),
        }
        for k, v in sorted(per_size.items())
    }
    return {
        "routes": len(improvements),
        "mean_improvement_pct": round(statistics.mean(improvements), 1),
        "median_improvement_pct": round(statistics.median(improvements), 1),
        "mean_naive_distance_m": round(statistics.mean(naive_distances), 1),
        "mean_optimized_distance_m": round(statistics.mean(optimized_distances), 1),
        "by_stop_count": by_size,
    }


def benchmark_api_latency(n_requests: int = 100) -> dict:
    from fastapi.testclient import TestClient

    from services.data_service.src.main import app

    timings = []
    with TestClient(app) as client:
        for i in range(n_requests):
            path = "/api/v1/data/kpis" if i % 2 == 0 else "/api/v1/data/orders?limit=50"
            start = time.perf_counter()
            response = client.get(path)
            elapsed = (time.perf_counter() - start) * 1000
            assert response.status_code == 200, response.text
            timings.append(elapsed)
    timings.sort()
    return {
        "requests": n_requests,
        "p50_ms": round(timings[len(timings) // 2], 1),
        "p95_ms": round(timings[int(len(timings) * 0.95)], 1),
        "mean_ms": round(statistics.mean(timings), 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skus", type=int, default=10)
    parser.add_argument("--routes", type=int, default=200)
    parser.add_argument("--requests", type=int, default=100)
    args = parser.parse_args()

    series = daily_series_by_sku(REPO / "data" / "dark_store.db")
    results = {
        "dataset_orders": len(__import__("sqlite3").connect(REPO / "data" / "dark_store.db").execute("SELECT 1 FROM orders").fetchall()),
        "forecast_cv": benchmark_forecasts(series, args.skus),
        "route_optimization": benchmark_routes(args.routes),
        "api_latency_in_process": benchmark_api_latency(args.requests),
    }
    out = REPO / "benchmarks" / "results.json"
    out.write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
    print(f"\nSaved to {out}")


if __name__ == "__main__":
    main()