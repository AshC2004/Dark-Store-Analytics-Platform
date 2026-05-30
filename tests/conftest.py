"""Shared test fixtures for DarkStore Analytics Platform tests."""
import json
import sqlite3
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import pytest


# ---------------------------------------------------------------------------
# Deterministic seed data (small: 20 SKUs, 50 orders, 3 staff)
# ---------------------------------------------------------------------------

SKUS = [f"SKU_{i:03d}" for i in range(1, 21)]
STAFF_IDS = ["STAFF_01", "STAFF_02", "STAFF_03"]


def _make_inventory():
    rows = []
    for i, sku in enumerate(SKUS):
        rows.append({
            "sku_id": sku,
            "product_name": f"Product {sku}",
            "category": ["Dairy", "Produce", "Snacks", "Beverages"][i % 4],
            "current_stock": 10 + i * 5,
            "reorder_threshold": 20,
            "shelf_location": f"{chr(65 + i % 10)}{(i % 10) + 1:02d}-1",
            "unit_price": round(1.5 + i * 0.5, 2),
            "expiry_date": (datetime.now() + timedelta(days=30 + i)).strftime("%Y-%m-%d"),
            "demand_rate": "medium",
        })
    return rows


def _make_orders():
    rows = []
    base_time = datetime.now() - timedelta(days=30)
    for i in range(50):
        ts = base_time + timedelta(hours=i * 12)
        items = [
            {"sku": SKUS[i % len(SKUS)], "qty": 2},
            {"sku": SKUS[(i + 1) % len(SKUS)], "qty": 1},
        ]
        fulfillment = 20.0 + (i % 15)
        rows.append({
            "order_id": f"ORD_{i:04d}",
            "timestamp": ts.isoformat(),
            "num_items": 2,
            "total_quantity": 3,
            "total_value": round(15.0 + i, 2),
            "status": ["Delivered", "Pending", "Picking"][i % 3],
            "assigned_staff": STAFF_IDS[i % len(STAFF_IDS)],
            "fulfillment_time_minutes": fulfillment,
            "is_delayed": int(fulfillment > 30),
            "target_time_minutes": 30,
            "items": json.dumps(items),
            "pick_start_time": None,
            "pick_end_time": None,
            "pack_end_time": None,
            "estimated_delivery": None,
            "delivery_time": None,
        })
    return rows


def _make_staff():
    return [
        {"staff_id": sid, "name": f"Staff {sid}", "role": "Picker"}
        for sid in STAFF_IDS
    ]


def _make_alerts():
    return [
        {
            "alert_id": f"ALT_{i:03d}",
            "alert_type": "LowStock",
            "severity": ["Critical", "High", "Medium"][i % 3],
            "status": "Open",
            "timestamp": datetime.now().isoformat(),
            "related_sku": SKUS[i % len(SKUS)],
            "related_order": None,
            "message": f"Alert message {i}",
        }
        for i in range(6)
    ]


@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory):
    """Create a small but complete SQLite test database."""
    db_file = tmp_path_factory.mktemp("data") / "test_dark_store.db"
    conn = sqlite3.connect(str(db_file))
    cur = conn.cursor()

    # inventory
    cur.execute("""
        CREATE TABLE inventory (
            sku_id TEXT, product_name TEXT, category TEXT,
            current_stock INTEGER, reorder_threshold INTEGER,
            shelf_location TEXT, unit_price REAL, expiry_date TEXT,
            demand_rate TEXT
        )
    """)
    inv = _make_inventory()
    cur.executemany(
        "INSERT INTO inventory VALUES (?,?,?,?,?,?,?,?,?)",
        [(r["sku_id"], r["product_name"], r["category"], r["current_stock"],
          r["reorder_threshold"], r["shelf_location"], r["unit_price"],
          r["expiry_date"], r["demand_rate"]) for r in inv],
    )

    # orders
    cur.execute("""
        CREATE TABLE orders (
            order_id TEXT, timestamp TEXT, num_items INTEGER,
            total_quantity INTEGER, total_value REAL, status TEXT,
            assigned_staff TEXT, fulfillment_time_minutes REAL,
            is_delayed INTEGER, target_time_minutes INTEGER, items TEXT,
            pick_start_time TEXT, pick_end_time TEXT, pack_end_time TEXT,
            estimated_delivery TEXT, delivery_time TEXT
        )
    """)
    orders = _make_orders()
    cur.executemany(
        "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(r["order_id"], r["timestamp"], r["num_items"], r["total_quantity"],
          r["total_value"], r["status"], r["assigned_staff"],
          r["fulfillment_time_minutes"], r["is_delayed"], r["target_time_minutes"],
          r["items"], r["pick_start_time"], r["pick_end_time"], r["pack_end_time"],
          r["estimated_delivery"], r["delivery_time"]) for r in orders],
    )

    # staff
    cur.execute("CREATE TABLE staff (staff_id TEXT, name TEXT, role TEXT)")
    cur.executemany("INSERT INTO staff VALUES (?,?,?)",
                    [(r["staff_id"], r["name"], r["role"]) for r in _make_staff()])

    # alerts
    cur.execute("""
        CREATE TABLE alerts (
            alert_id TEXT, alert_type TEXT, severity TEXT, status TEXT,
            timestamp TEXT, related_sku TEXT, related_order TEXT, message TEXT
        )
    """)
    cur.executemany(
        "INSERT INTO alerts VALUES (?,?,?,?,?,?,?,?)",
        [(r["alert_id"], r["alert_type"], r["severity"], r["status"],
          r["timestamp"], r["related_sku"], r["related_order"], r["message"])
         for r in _make_alerts()],
    )

    conn.commit()
    conn.close()
    return str(db_file)
