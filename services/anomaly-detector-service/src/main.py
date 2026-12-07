"""FastAPI application for anomaly-detector-service."""
from fastapi import Depends, FastAPI, Query
from contextlib import asynccontextmanager

from .detector import get_detector
from shared.models.anomaly import (
    OrderAnomalyRequest,
    OrderAnomaliesResponse,
    InventoryAnomaliesResponse,
    StaffAnomaliesResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_detector()
    yield


from shared.internal_auth import verify_internal_key

app = FastAPI(
    title="DarkStore Anomaly Detector Service",
    description="Anomaly detection service for operational monitoring",
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(verify_internal_key)]
)



@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "anomaly-detector-service"}


@app.post("/api/v1/anomalies/orders", response_model=OrderAnomaliesResponse)
async def detect_order_anomalies(request: OrderAnomalyRequest):
    """Detect anomalous order fulfillment using Isolation Forest."""
    detector = get_detector()
    anomalies = detector.detect_order_fulfillment_anomalies(contamination=request.contamination)

    return {
        "anomalies": anomalies,
        "total": len(anomalies),
        "contamination": request.contamination
    }


@app.get("/api/v1/anomalies/inventory", response_model=InventoryAnomaliesResponse)
async def detect_inventory_anomalies():
    """Detect inventory anomalies using Z-score method."""
    detector = get_detector()
    anomalies = detector.detect_inventory_anomalies()

    return {
        "anomalies": anomalies,
        "total": len(anomalies)
    }


@app.get("/api/v1/anomalies/staff", response_model=StaffAnomaliesResponse)
async def detect_staff_anomalies():
    """Detect staff performance anomalies."""
    detector = get_detector()
    anomalies = detector.detect_staff_performance_anomalies()

    return {
        "anomalies": anomalies,
        "total": len(anomalies)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
