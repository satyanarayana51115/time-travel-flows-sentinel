from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any, Dict, List
from src.workflows import run_subscription_time_travel

app = FastAPI(
    title="Time Travel Flows Sentinel API",
    version="1.0.0",
    description="Zero-LLM deterministic workflow time-travel and state-replay auditor.",
)


class SimulationRequest(BaseModel):
    simulate_payment_before_cutoff: bool = False


class SimulationResponse(BaseModel):
    scenario: str
    total_steps: int
    final_status: str
    timeline: List[Dict[str, Any]]


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "time-travel-flows-sentinel"}


@app.post("/simulate/subscription", response_model=SimulationResponse)
def simulate_subscription(req: SimulationRequest):
    timeline = run_subscription_time_travel(
        simulate_payment_before_cutoff=req.simulate_payment_before_cutoff
    )
    scenario = "PAID_IN_GRACE_WINDOW" if req.simulate_payment_before_cutoff else "UNPAID_SUSPENSION"
    return SimulationResponse(
        scenario=scenario,
        total_steps=len(timeline),
        final_status=timeline[-1]["status"],
        timeline=timeline,
    )