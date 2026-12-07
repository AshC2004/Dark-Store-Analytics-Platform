"""FastAPI application for data-service."""
from fastapi import Depends, FastAPI, Query, HTTPException
from contextlib import asynccontextmanager

from .database import get_processor, DataProcessor
from shared.models.data import (
    KPIsResponse,
    OrdersResponse,
    InventoryResponse,
    LowStockResponse,
    AlertsResponse,
    StaffPerformanceResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load data
    get_processor()
    yield
    # Shutdown: nothing special needed


from shared.internal_auth import verify_internal_key

app = FastAPI(
    title="DarkStore Data Service",
    description="Central data access service for DarkStore Analytics Platform",
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(verify_internal_key)]
)



@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "data-service"}


@app.get("/api/v1/data/kpis", response_model=KPIsResponse)
async def get_kpis():
    """Get summary KPIs for the dashboard."""
    processor = get_processor()
    return processor.get_summary_kpis()


@app.get("/api/v1/data/orders", response_model=OrdersResponse)
async def get_orders(
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0)
):
    """Get orders list with pagination."""
    processor = get_processor()
    orders = processor.get_orders(limit=limit, offset=offset)
    return {
        "orders": orders,
        "total": len(processor.orders_df),
    }


@app.get("/api/v1/data/inventory", response_model=InventoryResponse)
async def get_inventory(
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0)
):
    """Get inventory list with pagination."""
    processor = get_processor()
    items = processor.get_inventory(limit=limit, offset=offset)
    return {
        "items": items,
        "total": len(processor.inventory_df),
    }


@app.get("/api/v1/data/inventory/low-stock", response_model=LowStockResponse)
async def get_low_stock(
    limit: int = Query(default=20, ge=1, le=100)
):
    """Get low stock items with recommendations."""
    processor = get_processor()
    items = processor.get_low_stock_items(limit=limit)
    return {
        "items": items,
        "total": len(items)
    }


@app.get("/api/v1/data/alerts", response_model=AlertsResponse)
async def get_alerts(
    limit: int = Query(default=50, ge=1, le=200)
):
    """Get active alerts sorted by severity."""
    processor = get_processor()
    alerts = processor.get_active_alerts(limit=limit)
    return {
        "alerts": alerts,
        "total": len(alerts)
    }


@app.get("/api/v1/data/staff/performance", response_model=StaffPerformanceResponse)
async def get_staff_performance():
    """Get staff performance metrics."""
    processor = get_processor()
    staff = processor.get_staff_performance()
    return {
        "staff": staff,
        "total": len(staff)
    }


# ==================== INTERNAL SERVICE-TO-SERVICE ENDPOINTS ====================
# These endpoints return full datasets for consumption by other microservices.
# They are not paginated and are intended for internal use only.

@app.get("/api/v1/internal/orders")
async def get_all_orders():
    """[Internal] Return all orders as a JSON list for service-to-service use."""
    processor = get_processor()
    return {"orders": processor.get_orders(limit=len(processor.orders_df), offset=0)}


@app.get("/api/v1/internal/inventory")
async def get_all_inventory():
    """[Internal] Return all inventory items as a JSON list for service-to-service use."""
    processor = get_processor()
    return {"items": processor.get_inventory(limit=len(processor.inventory_df), offset=0)}


@app.get("/api/v1/internal/staff")
async def get_all_staff():
    """[Internal] Return all staff performance data for service-to-service use."""
    processor = get_processor()
    return {"staff": processor.get_staff_performance()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
