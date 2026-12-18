from fastapi.testclient import TestClient
from src.api import app
from src.flow_engine import TimeTravelFlowEngine
from src.workflows import start_trial, check_expiry_and_billing, enforce_grace_cutoff, apply_late_payment

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_unpaid_subscription_suspends_on_day_18():
    res = client.post("/simulate/subscription", json={"simulate_payment_before_cutoff": False})
    assert res.status_code == 200
    data = res.json()
    assert data["final_status"] == "SUSPENDED"
    assert data["timeline"][-1]["state"]["access_enabled"] is False


def test_paid_inside_grace_period_activates_plan():
    res = client.post("/simulate/subscription", json={"simulate_payment_before_cutoff": True})
    assert res.status_code == 200
    data = res.json()
    assert data["final_status"] == "ACTIVE_PAID"
    assert data["timeline"][-1]["state"]["plan"] == "PRO_ANNUAL"


def test_engine_rewind_and_alternate_branch():
    engine = TimeTravelFlowEngine("rewind-001", {"status": "NEW", "payment_received": False})
    engine.execute_step("Start Trial", "2026-12-01T10:00:00Z", start_trial)
    engine.execute_step("Day 14 Check", "2026-12-15T10:00:00Z", check_expiry_and_billing)
    engine.execute_step("Day 18 Cutoff", "2026-12-19T10:00:00Z", enforce_grace_cutoff)
    assert engine.state["status"] == "SUSPENDED"

    # Time-travel back to Day 14 (index 1)
    engine.rewind_to(1)
    assert engine.state["status"] == "GRACE_PERIOD"

    # Replay alternate branch with payment on Day 16
    engine.execute_step("Day 16 Payment", "2026-12-17T12:00:00Z", apply_late_payment)
    assert engine.state["status"] == "ACTIVE_PAID"
    assert engine.state["access_enabled"] is True