from datetime import datetime, timezone
from typing import Any, Callable, Dict, List
from copy import deepcopy
from freezegun import freeze_time
from pydantic import BaseModel, Field


class FlowSnapshot(BaseModel):
    step_name: str
    timestamp_utc: str
    state: Dict[str, Any]
    status: str
    notes: str = ""


class TimeTravelFlowEngine:
    """Zero-LLM deterministic engine to execute, snapshot, and replay workflows across time."""

    def __init__(self, flow_id: str, initial_state: Dict[str, Any]):
        self.flow_id = flow_id
        self.state: Dict[str, Any] = deepcopy(initial_state)
        self.timeline: List[FlowSnapshot] = []

    def execute_step(
        self,
        step_name: str,
        target_time_utc: str,
        action: Callable[[Dict[str, Any], datetime], Dict[str, Any]],
        notes: str = "",
    ) -> FlowSnapshot:
        """Execute a workflow step at a frozen UTC timestamp and capture a state snapshot."""
        with freeze_time(target_time_utc):
            now_utc = datetime.now(timezone.utc)
            updated_state = action(deepcopy(self.state), now_utc)
            self.state = deepcopy(updated_state)

            snapshot = FlowSnapshot(
                step_name=step_name,
                timestamp_utc=now_utc.isoformat(),
                state=deepcopy(self.state),
                status=self.state.get("status", "UNKNOWN"),
                notes=notes,
            )
            self.timeline.append(snapshot)
            return snapshot

    def rewind_to(self, step_index: int) -> FlowSnapshot:
        """Time-travel (rollback) engine state to a previous snapshot index."""
        if step_index < 0 or step_index >= len(self.timeline):
            raise IndexError(f"Invalid snapshot index: {step_index}")
        target = self.timeline[step_index]
        self.state = deepcopy(target.state)
        self.timeline = self.timeline[: step_index + 1]
        return target

    def get_timeline(self) -> List[Dict[str, Any]]:
        return [snap.model_dump() for snap in self.timeline]