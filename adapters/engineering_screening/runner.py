"""JSON subprocess adapter for static hydrostatic, buoyancy and pipe-loss screening."""
from __future__ import annotations

import json
import sys

from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request
from gaiagenesis.models.engineering_screening import run_engineering_screen

ADAPTER_ID = "GAIAGENESIS_ENGINEERING_SCREENING_V1"
ADAPTER_VERSION = "0.1.0"


def execute_request(request: dict) -> dict:
    validate_request(request)
    if set(request["params"]) != {"config"} or not isinstance(request["params"]["config"], dict):
        raise ValueError("Engineering screening adapter params must contain exactly one config object.")
    result = run_engineering_screen(request["params"]["config"])
    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": "success",
        "result": result,
        "diagnostics": [{
            "severity": "warning",
            "code": "ENGINEERING_SCREENING_ONLY",
            "message": "Static first-principles screening equations; not a structural, CFD or safety certification solver.",
        }],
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
        response = execute_request(json.load(sys.stdin))
        sys.stdout.write(json.dumps(response, sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        sys.stderr.write(f"Engineering screening adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
