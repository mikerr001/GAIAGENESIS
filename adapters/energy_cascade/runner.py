"""Exploratory adapter for the pinned Energy Cascade AMI lettuce model."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any, Callable

from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request

SOURCE_REVISION = "c0f5f3e890732ac1416ec8bbb1eb90e444e81e90"
SOURCE_REPOSITORY = "https://github.com/donaldscoon/Energy_Cascade_Models"
FIELDS = ("t", "TEMP", "RH", "PPFD", "CO2", "H", "P_ATM")


def _finite(value: Any, name: str, minimum: float, maximum: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
    result = float(value)
    if result < minimum or result > maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}.")
    return result


def _validate_config(config: Any) -> dict[str, Any]:
    required = {
        "scenario_id",
        "forcing",
        "initial_total_crop_biomass_native",
        "canopy_closure_diagnostic_days",
    }
    if not isinstance(config, dict) or set(config) != required:
        raise ValueError(f"Energy Cascade config fields must be exactly {sorted(required)}.")
    if config["scenario_id"] != "cea_lettuce_ami_exploratory":
        raise ValueError("Only the pinned exploratory CEA lettuce AMI profile is admitted.")
    initial = _finite(config["initial_total_crop_biomass_native"], "initial_total_crop_biomass_native", 0, 1e9)
    t_a = _finite(config["canopy_closure_diagnostic_days"], "canopy_closure_diagnostic_days", 0.01, 365)
    forcing = config["forcing"]
    if not isinstance(forcing, list) or not 2 <= len(forcing) <= 365:
        raise ValueError("forcing must contain between 2 and 365 daily rows.")
    normalized = []
    for index, row in enumerate(forcing):
        if not isinstance(row, dict) or set(row) != set(FIELDS):
            raise ValueError(f"forcing row {index} must contain exactly {list(FIELDS)}.")
        day = _finite(row["t"], f"forcing[{index}].t", 14, 10000)
        if not day.is_integer() or day != 14 + index:
            raise ValueError("AMI forcing must use consecutive integer days beginning at day 14 after seeding.")
        normalized.append({
            "t": int(day),
            "TEMP": _finite(row["TEMP"], f"forcing[{index}].TEMP", -10, 60),
            "RH": _finite(row["RH"], f"forcing[{index}].RH", 0, 100),
            "PPFD": _finite(row["PPFD"], f"forcing[{index}].PPFD", 0, 2500),
            "CO2": _finite(row["CO2"], f"forcing[{index}].CO2", 100, 5000),
            "H": _finite(row["H"], f"forcing[{index}].H", 0, 24),
            "P_ATM": _finite(row["P_ATM"], f"forcing[{index}].P_ATM", 50, 120),
        })
    return {
        "scenario_id": config["scenario_id"],
        "forcing": normalized,
        "initial_total_crop_biomass_native": initial,
        "canopy_closure_diagnostic_days": t_a,
    }


def _json_scalar(value: Any) -> Any:
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Energy Cascade returned a non-finite numeric output.")
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _run_ami(config: dict[str, Any]) -> Any:
    import pandas as pd

    root = Path(__file__).resolve().parents[2]
    source = root / "tools" / "energy-cascade-models"
    if not (source / "Dynamic_ECs.py").is_file() or not (source / "Init.py").is_file():
        raise RuntimeError("Pinned Energy Cascade source is not initialised.")
    sys.path.insert(0, str(source))
    from Dynamic_ECs import AMI

    with tempfile.TemporaryDirectory(prefix="gaiagenesis-energy-cascade-") as temp:
        input_path = Path(temp) / "forcing.csv"
        pd.DataFrame(config["forcing"]).to_csv(input_path, index=False)
        return AMI(
            input_file=str(input_path),
            TCB=config["initial_total_crop_biomass_native"],
            t_A=config["canopy_closure_diagnostic_days"],
            output=temp,
            save_output=False,
        )


def _serialize(frame: Any) -> list[dict[str, Any]]:
    rows = frame.to_dict(orient="records")
    if not rows:
        raise ValueError("Energy Cascade AMI returned no daily records.")
    return [{str(key): _json_scalar(value) for key, value in row.items()} for row in rows]


def execute_request(
    request: dict[str, Any],
    simulation_runner: Callable[[dict[str, Any]], Any] | None = None,
) -> dict[str, Any]:
    validate_request(request)
    if set(request["params"]) != {"config"}:
        raise ValueError("Energy Cascade adapter params must contain only config.")
    config = _validate_config(request["params"]["config"])
    frame = (simulation_runner or _run_ami)(config)
    records = _serialize(frame)
    expected_days = [row["t"] for row in config["forcing"]]
    actual_days = [int(row["DAS"]) for row in records]
    if actual_days != expected_days:
        raise ValueError("Energy Cascade output day sequence does not match the forcing input.")
    input_bytes = json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": "success",
        "result": {
            "engine": "Energy Cascade Models",
            "model_id": "ENERGY_CASCADE_AMI_LETTUCE",
            "scenario_id": config["scenario_id"],
            "time_basis": "daily",
            "row_count": len(records),
            "native_units_status": "UNVERIFIED",
            "canonical_resource_mapping": "DISABLED_PENDING_EQUATION_AND_UNIT_AUDIT",
            "native_outputs": records,
        },
        "diagnostics": [
            {"severity": "warning", "code": "ARCH_EXPLORE_ONLY", "message": "This adapter is an exploratory execution path, not a calibrated or validated crop model."},
            {"severity": "warning", "code": "NUTRIENT_UPTAKE_NOT_MODELLED", "message": "The pinned AMI model does not provide explicit N/P nutrient-solution uptake states."},
            {"severity": "warning", "code": "NATIVE_UNITS_UNVERIFIED", "message": "Native output units and area/time bases have not yet been independently audited; no canonical resource fluxes are emitted."},
            {"severity": "warning", "code": "CANOPY_PARAMETER_DIAGNOSTIC_ONLY", "message": "The upstream AMI t_A argument is recorded in output but does not drive the AMI growth calculation."},
            {"severity": "warning", "code": "POTENTIAL_PRODUCTION_ASSUMPTION", "message": "Do not interpret this model as a nutrient-limited hydroponic root-zone model."},
        ],
        "provenance": {
            "adapter_id": "energy-cascade-ami",
            "adapter_version": "0.1.0",
            "upstream_status": "pending_admission",
            "source_repository": SOURCE_REPOSITORY,
            "source_revision": SOURCE_REVISION,
            "source_license": "MIT",
            "input_sha256": hashlib.sha256(input_bytes).hexdigest(),
            "model_maturity": "IMPLEMENTED",
            "evidence_status": "NOT_ASSESSED",
            "execution_profile": "ARCH_EXPLORE",
            "model_scope": "Daily controlled-environment lettuce growth exploration",
        },
    }


def main() -> int:
    try:
        request = json.load(sys.stdin)
        sys.stdout.write(json.dumps(execute_request(request), sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        traceback.print_exc(file=sys.stderr)
        sys.stderr.write(f"Energy Cascade AMI adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
