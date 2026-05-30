"""FastAPI API Gateway for DarkStore Analytics Platform."""
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import httpx
from typing import Dict, Any
import os

from .auth import verify_api_key, INTERNAL_SERVICE_KEY

# Service URLs (configurable via environment variables)
DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://localhost:8001")
FORECASTER_SERVICE_URL = os.getenv("FORECASTER_SERVICE_URL", "http://localhost:8002")
ROUTE_OPTIMIZER_SERVICE_URL = os.getenv("ROUTE_OPTIMIZER_SERVICE_URL", "http://localhost:8003")
ANOMALY_DETECTOR_SERVICE_URL = os.getenv("ANOMALY_DETECTOR_SERVICE_URL", "http://localhost:8004")
AFFINITY_ANALYZER_SERVICE_URL = os.getenv("AFFINITY_ANALYZER_SERVICE_URL", "http://localhost:8005")
EVENT_SIMULATOR_SERVICE_URL = os.getenv("EVENT_SIMULATOR_SERVICE_URL", "http://localhost:8006")

# Allowed dashboard origin for CORS
DASHBOARD_ORIGIN = os.getenv("DASHBOARD_ORIGIN", "http://localhost:3000")

SERVICE_MAP = {
    "data": DATA_SERVICE_URL,
    "forecast": FORECASTER_SERVICE_URL,
    "routes": ROUTE_OPTIMIZER_SERVICE_URL,
    "anomalies": ANOMALY_DETECTOR_SERVICE_URL,
    "affinity": AFFINITY_ANALYZER_SERVICE_URL,
    "simulate": EVENT_SIMULATOR_SERVICE_URL,
}

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="DarkStore API Gateway",
    description="API Gateway for DarkStore Analytics Platform microservices",
    version="1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[DASHBOARD_ORIGIN],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
)

# Internal headers forwarded to downstream services
_INTERNAL_HEADERS: Dict[str, str] = (
    {"X-Internal-Key": INTERNAL_SERVICE_KEY} if INTERNAL_SERVICE_KEY else {}
)


async def proxy_request(service_url: str, path: str, method: str = "GET",
                        params: Dict = None, json_data: Any = None) -> Dict:
    """Proxy request to a downstream service, forwarding the internal service key."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        url = f"{service_url}{path}"
        try:
            if method == "GET":
                response = await client.get(url, params=params, headers=_INTERNAL_HEADERS)
            elif method == "POST":
                response = await client.post(url, json=json_data, params=params,
                                             headers=_INTERNAL_HEADERS)
            else:
                raise HTTPException(status_code=405, detail=f"Method {method} not allowed")

            if response.status_code >= 400:
                raise HTTPException(status_code=response.status_code, detail=response.text)

            return response.json()
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail=f"Service unavailable: {service_url}")
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="Request timed out")


# ==================== HEALTH (no auth) ====================

@app.get("/health")
async def health_check():
    """Gateway health check."""
    return {"status": "healthy", "service": "api-gateway"}


@app.get("/health/all")
async def all_services_health():
    """Check health of all services."""
    health_status = {"api-gateway": "healthy"}

    async with httpx.AsyncClient(timeout=5.0) as client:
        for service_name, service_url in SERVICE_MAP.items():
            try:
                response = await client.get(f"{service_url}/health")
                health_status[service_name] = "healthy" if response.status_code == 200 else "unhealthy"
            except Exception:
                health_status[service_name] = "unavailable"

    return health_status


# ==================== DATA SERVICE ROUTES ====================

@app.get("/api/v1/data/kpis")
@limiter.limit("100/minute")
async def get_kpis(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/data/kpis")


@app.get("/api/v1/data/orders")
@limiter.limit("100/minute")
async def get_orders(request: Request, limit: int = 100, offset: int = 0,
                     _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/data/orders",
                               params={"limit": limit, "offset": offset})


@app.get("/api/v1/data/inventory")
@limiter.limit("100/minute")
async def get_inventory(request: Request, limit: int = 100, offset: int = 0,
                        _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/data/inventory",
                               params={"limit": limit, "offset": offset})


@app.get("/api/v1/data/inventory/low-stock")
@limiter.limit("100/minute")
async def get_low_stock(request: Request, limit: int = 20,
                        _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/data/inventory/low-stock",
                               params={"limit": limit})


@app.get("/api/v1/data/alerts")
@limiter.limit("100/minute")
async def get_alerts(request: Request, limit: int = 50,
                     _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/data/alerts",
                               params={"limit": limit})


@app.get("/api/v1/data/staff/performance")
@limiter.limit("100/minute")
async def get_staff_performance(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/data/staff/performance")


# ==================== DATA SERVICE INTERNAL ROUTES ====================

@app.get("/api/v1/internal/orders")
@limiter.limit("100/minute")
async def get_all_orders_internal(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/internal/orders")


@app.get("/api/v1/internal/inventory")
@limiter.limit("100/minute")
async def get_all_inventory_internal(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/internal/inventory")


@app.get("/api/v1/internal/staff")
@limiter.limit("100/minute")
async def get_all_staff_internal(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(DATA_SERVICE_URL, "/api/v1/internal/staff")


# ==================== FORECASTER SERVICE ROUTES ====================

@app.post("/api/v1/forecast/sku")
@limiter.limit("20/minute")
async def forecast_sku(request: Request, _key: str = Depends(verify_api_key)):
    json_data = await request.json()
    return await proxy_request(FORECASTER_SERVICE_URL, "/api/v1/forecast/sku",
                               method="POST", json_data=json_data)


@app.post("/api/v1/forecast/compare")
@limiter.limit("20/minute")
async def compare_models(request: Request, _key: str = Depends(verify_api_key)):
    json_data = await request.json()
    return await proxy_request(FORECASTER_SERVICE_URL, "/api/v1/forecast/compare",
                               method="POST", json_data=json_data)


# ==================== ROUTE OPTIMIZER SERVICE ROUTES ====================

@app.post("/api/v1/routes/optimize")
@limiter.limit("20/minute")
async def optimize_route(request: Request, _key: str = Depends(verify_api_key)):
    json_data = await request.json()
    return await proxy_request(ROUTE_OPTIMIZER_SERVICE_URL, "/api/v1/routes/optimize",
                               method="POST", json_data=json_data)


@app.post("/api/v1/routes/batch")
@limiter.limit("20/minute")
async def batch_optimize(request: Request, _key: str = Depends(verify_api_key)):
    json_data = await request.json()
    return await proxy_request(ROUTE_OPTIMIZER_SERVICE_URL, "/api/v1/routes/batch",
                               method="POST", json_data=json_data)


# ==================== ANOMALY DETECTOR SERVICE ROUTES ====================

@app.post("/api/v1/anomalies/orders")
@limiter.limit("20/minute")
async def detect_order_anomalies(request: Request, _key: str = Depends(verify_api_key)):
    json_data = await request.json()
    return await proxy_request(ANOMALY_DETECTOR_SERVICE_URL, "/api/v1/anomalies/orders",
                               method="POST", json_data=json_data)


@app.get("/api/v1/anomalies/inventory")
@limiter.limit("100/minute")
async def detect_inventory_anomalies(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(ANOMALY_DETECTOR_SERVICE_URL, "/api/v1/anomalies/inventory")


@app.get("/api/v1/anomalies/staff")
@limiter.limit("100/minute")
async def detect_staff_anomalies(request: Request, _key: str = Depends(verify_api_key)):
    return await proxy_request(ANOMALY_DETECTOR_SERVICE_URL, "/api/v1/anomalies/staff")


# ==================== AFFINITY ANALYZER SERVICE ROUTES ====================

@app.get("/api/v1/affinity/pairs")
@limiter.limit("100/minute")
async def get_affinity_pairs(request: Request, top_n: int = 20, min_lift: float = 1.0,
                              _key: str = Depends(verify_api_key)):
    return await proxy_request(AFFINITY_ANALYZER_SERVICE_URL, "/api/v1/affinity/pairs",
                               params={"top_n": top_n, "min_lift": min_lift})


@app.get("/api/v1/affinity/recommendations")
@limiter.limit("100/minute")
async def get_colocation_recommendations(request: Request, distance_threshold: int = 50,
                                          _key: str = Depends(verify_api_key)):
    return await proxy_request(AFFINITY_ANALYZER_SERVICE_URL, "/api/v1/affinity/recommendations",
                               params={"distance_threshold": distance_threshold})


# ==================== EVENT SIMULATOR SERVICE ROUTES ====================

@app.post("/api/v1/simulate/scenario")
@limiter.limit("20/minute")
async def run_simulation(request: Request, _key: str = Depends(verify_api_key)):
    json_data = await request.json()
    return await proxy_request(EVENT_SIMULATOR_SERVICE_URL, "/api/v1/simulate/scenario",
                               method="POST", json_data=json_data)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
