"""SIMOC-ABM JSON adapter. Executes upstream code in a separate process."""
from __future__ import annotations
import copy
import json
import sys
from pathlib import Path
from typing import Any, Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request

ADAPTER_ID = "simoc-abm"
ADAPTER_VERSION = "0.1.0"
UPSTREAM_REVISION = "d77f44f1f76e78de3d4686c34497288f1eadaa6b"

def _load_agent_model():
    root = Path(__file__).resolve().parents[2]
    source = root / "tools" / "simoc-abm" / "src"
    if not (source / "simoc_abm" / "agent_model.py").is_file():
        raise RuntimeError("SIMOC-ABM submodule is not initialized; run git submodule update --init tools/simoc-abm")
    sys.path.insert(0, str(source))
    from simoc_abm.agent_model import AgentModel
    return AgentModel

def execute_request(request: dict[str, Any], model_factory: Any | None = None) -> dict[str, Any]:
    validate_request(request)
    params = request["params"]
    allowed = {"config", "dT", "max_steps"}
    unknown = set(params) - allowed
    if unknown:
        raise ValueError(f"unsupported SIMOC adapter params: {sorted(unknown)}")
    config = params.get("config")
    if not isinstance(config, dict) or not config:
        raise ValueError("params.config must be a complete SIMOC AgentModel.from_config object")
    dt = params.get("dT", 1)
    max_steps = params.get("max_steps", 24)
    if isinstance(dt, bool) or not isinstance(dt, int) or dt <= 0:
        raise ValueError("params.dT must be a positive integer in SIMOC's hour time base")
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
        raise ValueError("params.max_steps must be a positive integer")
    factory = model_factory or _load_agent_model()
    model = factory.from_config(**copy.deepcopy(config))
    model.run(dT=dt, max_steps=max_steps)
    records = model.get_records(static=True)
    # Reject NaN/Infinity and non-JSON objects at the process boundary.
    json.dumps(records, allow_nan=False)
    terminated = bool(model.is_terminated)
    status = "success" if terminated else "partial"
    diagnostics = []
    if not terminated:
        diagnostics.append({
            "severity": "warning",
            "code": "SIMOC_MAX_STEPS_REACHED",
            "message": "SIMOC did not meet a termination condition before max_steps.",
        })
    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": status,
        "result": {
            "engine": "SIMOC-ABM",
            "step_num": model.step_num,
            "elapsed_seconds": model.elapsed_time.total_seconds(),
            "terminated": terminated,
            "termination_reason": model.termination_reason,
            "records": records,
        },
        "diagnostics": diagnostics,
        "provenance": {
            "adapter_id": ADAPTER_ID,
            "adapter_version": ADAPTER_VERSION,
            "upstream_status": "pending_admission",
            "upstream_repository": "https://github.com/overthesun/simoc-abm",
            "upstream_revision": UPSTREAM_REVISION,
            "upstream_license": "GPL-3.0",
        },
    }

def main() -> int:
    try:
        request = json.load(sys.stdin)
        response = execute_request(request)
        sys.stdout.write(json.dumps(response, sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        sys.stderr.write(f"SIMOC adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
