"""FastAPI application for route-optimizer-service."""
from fastapi import Depends, FastAPI, HTTPException

from .optimizer import get_optimizer
from shared.models.route import (
    RouteOptimizeRequest,
    RouteOptimizeResponse,
    BatchRouteRequest,
    BatchRouteResponse,
)


from shared.internal_auth import verify_internal_key

app = FastAPI(
    title="DarkStore Route Optimizer Service",
    description="Route optimization service for warehouse picking operations",
    version="1.0.0",
    dependencies=[Depends(verify_internal_key)]
)



@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "route-optimizer-service"}


@app.post("/api/v1/routes/optimize", response_model=RouteOptimizeResponse)
async def optimize_route(request: RouteOptimizeRequest):
    """Optimize picking route for a single order."""
    optimizer = get_optimizer()

    if request.method.value not in ['nn', '2opt', 'nn+2opt']:
        raise HTTPException(status_code=400, detail="Invalid method. Use 'nn', '2opt', or 'nn+2opt'")

    result = optimizer.optimize_route(request.pick_list, method=request.method.value)
    return result


@app.post("/api/v1/routes/batch", response_model=BatchRouteResponse)
async def batch_optimize(request: BatchRouteRequest):
    """Optimize routes for batched orders."""
    optimizer = get_optimizer()

    batches = optimizer.batch_route(
        orders_pick_lists=request.orders_pick_lists,
        picker_capacity=request.picker_capacity
    )

    total_items = sum(len(pl) for pl in request.orders_pick_lists)
    total_distance = sum(b['distance'] for b in batches)
    total_time = sum(b['estimated_time_minutes'] for b in batches)

    return {
        "batches": batches,
        "total_batches": len(batches),
        "total_items": total_items,
        "total_distance": round(total_distance, 2),
        "total_time_minutes": round(total_time, 2)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
