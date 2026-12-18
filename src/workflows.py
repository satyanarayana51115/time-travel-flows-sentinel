from datetime import datetime, timedelta
from typing import Any, Dict, List
from src.flow_engine import TimeTravelFlowEngine


def start_trial(state: Dict[str, Any], now: datetime) -> Dict[str, Any]:
    state["status"] = "TRIAL_ACTIVE"
    state["plan"] = "PRO_TRIAL"
    state["trial_started_at"] = now.isoformat()
    state["trial_ends_at"] = (now + timedelta(days=14)).isoformat()
    state["access_enabled"] = True
    return state


def check_expiry_and_billing(state: Dict[str, Any], now: datetime) -> Dict[str, Any]:
    trial_ends = datetime.fromisoformat(state["trial_ends_at"])
    if now >= trial_ends and not state.get("payment_received", False):
        state["status"] = "GRACE_PERIOD"
        state["grace_ends_at"] = (trial_ends + timedelta(days=3)).isoformat()
        state["access_enabled"] = True
    elif now >= trial_ends and state.get("payment_received", False):
        state["status"] = "ACTIVE_PAID"
        state["plan"] = "PRO_ANNUAL"
        state["access_enabled"] = True
    return state


def enforce_grace_cutoff(state: Dict[str, Any], now: datetime) -> Dict[str, Any]:
    if state["status"] == "GRACE_PERIOD":
        grace_ends = datetime.fromisoformat(state["grace_ends_at"])
        if now >= grace_ends and not state.get("payment_received", False):
            state["status"] = "SUSPENDED"
            state["access_enabled"] = False
    return state


def apply_late_payment(state: Dict[str, Any], now: datetime) -> Dict[str, Any]:
    state["payment_received"] = True
    state["paid_at"] = now.isoformat()
    state["status"] = "ACTIVE_PAID"
    state["plan"] = "PRO_ANNUAL"
    state["access_enabled"] = True
    return state


def run_subscription_time_travel(simulate_payment_before_cutoff: bool = False) -> List[Dict[str, Any]]:
    engine = TimeTravelFlowEngine(
        flow_id="sub-flow-001",
        initial_state={"customer": "Thirumala Demo", "payment_received": False, "status": "NEW"},
    )

    # Day 0: Trial Starts
    engine.execute_step(
        step_name="1. Start 14-Day Trial",
        target_time_utc="2026-12-01T10:00:00Z",
        action=start_trial,
        notes="Trial activated for 14 days.",
    )

    # Day 14: Trial Expires
    engine.execute_step(
        step_name="2. Trial Expiry Check (Day 14)",
        target_time_utc="2026-12-15T10:00:00Z",
        action=check_expiry_and_billing,
        notes="No payment found; moved to 3-day grace period.",
    )

    if simulate_payment_before_cutoff:
        # Day 16: Payment received inside grace period
        engine.execute_step(
            step_name="3. Payment Received (Day 16)",
            target_time_utc="2026-12-17T12:00:00Z",
            action=apply_late_payment,
            notes="Customer paid inside grace window; upgraded to ACTIVE_PAID.",
        )
    else:
        # Day 18: Grace period ends -> Suspended
        engine.execute_step(
            step_name="3. Grace Cutoff Check (Day 18)",
            target_time_utc="2026-12-19T10:00:00Z",
            action=enforce_grace_cutoff,
            notes="Grace period expired without payment; account suspended.",
        )

    return engine.get_timeline()