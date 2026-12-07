"""FastAPI application for event-simulator-service."""
from fastapi import Depends, FastAPI, HTTPException
from datetime import datetime
from contextlib import asynccontextmanager

from .simulator import get_simulator
from shared.models.simulation import SimulationRequest, SimulationResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_simulator()
    yield


from shared.internal_auth import verify_internal_key

app = FastAPI(
    title="DarkStore Event Simulator Service",
    description="Event simulation service for scenario testing",
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(verify_internal_key)]
)



@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "event-simulator-service"}


@app.post("/api/v1/simulate/scenario", response_model=SimulationResponse)
async def run_simulation(request: SimulationRequest):
    """Run a simulation scenario."""
    simulator = get_simulator()

    scenario_type = request.scenario_type.value
    kwargs = {}
    if scenario_type == 'normal':
        kwargs['duration_hours'] = request.duration_hours
        kwargs['orders_per_hour'] = request.orders_per_hour
    elif scenario_type == 'flash_sale':
        kwargs['duration_hours'] = request.duration_hours
        kwargs['uplift_factor'] = request.uplift_factor
    elif scenario_type == 'supply_delay':
        kwargs['delay_days'] = request.delay_days

    start_time = datetime.now()
    events = simulator.generate_scenario(scenario_type, start_time, **kwargs)
    metrics = simulator.get_metrics()

    events_dicts = [e.to_dict() for e in events]

    return {
        "scenario_type": scenario_type,
        "events": events_dicts,
        "metrics": metrics
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
