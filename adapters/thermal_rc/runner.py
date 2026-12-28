"""GAIAGENESIS thermal RC adapter; standard-library-only deterministic screening."""
from __future__ import annotations

import json
import sys

from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request
from gaiagenesis.models.thermal_rc import run_thermal_rc

ADAPTER_ID = "GAIAGENESIS_THERMAL_RC_V1"
ADAPTER_VERSION = "0.1.0"


def execute_request(request: dict) -> dict:
    validate_request(request)
    params = request["params"]
    if set(params) != {"config"} or not isinstance(params["config"], dict):
        raise ValueError("Thermal RC adapter params must contain exactly one config object.")
    result = run_thermal_rc(params["config"])
    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": "success",
        "result": result,
        "diagnostics": [
            {
                "severity": "warning",
                "code": "THERMAL_RC_SCREENING_ONLY",
                "message": "Single-zone lumped energy balance; not a validated enclosure thermal model or multiphysics solver.",
            }
        ],
        "provenance": {
            "adapter_id": ADAPTER_ID,
            "adapter_version": ADAPTER_VERSION,
            "upstream_status": "not_applicable",
            "model_maturity": "IMPLEMENTED",
            "execution_profile": "ARCH_EXPLORE",
            "evidence_status": "NOT_ASSESSED",
        },
    }


def main() -> int:
    try:
        request = json.load(sys.stdin)
        response = execute_request(request)
        sys.stdout.write(json.dumps(response, sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        sys.stderr.write(f"Thermal RC adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
