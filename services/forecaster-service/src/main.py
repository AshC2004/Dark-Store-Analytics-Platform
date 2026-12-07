"""FastAPI application for forecaster-service."""
from fastapi import Depends, FastAPI, HTTPException
from contextlib import asynccontextmanager

from .forecaster import get_forecaster
from shared.models.forecast import ForecastRequest, ForecastResponse, CompareRequest, ModelComparison


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_forecaster()
    yield


from shared.internal_auth import verify_internal_key

app = FastAPI(
    title="DarkStore Forecaster Service",
    description="Demand forecasting service with multi-model support",
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(verify_internal_key)]
)



@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "forecaster-service"}


@app.post("/api/v1/forecast/sku", response_model=ForecastResponse)
async def forecast_sku(request: ForecastRequest):
    """Forecast demand for a single SKU."""
    forecaster = get_forecaster()
    result = forecaster.forecast_sku(
        sku_id=request.sku_id,
        forecast_days=request.forecast_days,
        mode=request.mode.value,
    )

    if not result.get('has_data', False) and 'error' not in result:
        raise HTTPException(status_code=404, detail=result.get('message', 'SKU not found'))

    return result


@app.post("/api/v1/forecast/compare", response_model=ModelComparison)
async def compare_models(request: CompareRequest):
    """Compare all models for a specific SKU."""
    forecaster = get_forecaster()
    result = forecaster.compare_models(
        sku_id=request.sku_id,
        forecast_days=request.forecast_days
    )

    if 'error' in result:
        raise HTTPException(status_code=400, detail=result['error'])

    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
