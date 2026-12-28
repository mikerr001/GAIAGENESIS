from __future__ import annotations

import sys
from pathlib import Path

from gaiagenesis.adapters.process import ProcessAdapter

ROOT = Path(__file__).resolve().parents[1]
request = {
    "contract_version": "1.0.0",
    "run_id": "greenlight-constant-weather-smoke",
    "params": {
        "config": {
            "scenario_id": "greenlight_tomato_exploratory",
            "model_profile": "katzin_2021_greenhouse_tomato",
            "weather_file": None,
            "simulation_days": 1,
            "timeout_seconds": 300,
        }
    },
}
adapter = ProcessAdapter(
    adapter_id="greenlight-tomato",
    adapter_version="0.1.0",
    command=(sys.executable, "adapters/greenlight/runner.py"),
    timeout_seconds=360,
    cwd=ROOT,
)
result = adapter.run(request)
assert result["run_id"] == request["run_id"]
assert result["result"]["engine"] == "GreenLight"
assert result["result"]["native_output"]["row_count"] >= 2
assert result["result"]["canonical_resource_mapping"] == "DISABLED_PENDING_EQUATION_UNIT_AND_AREA_BASIS_AUDIT"
assert result["provenance"]["source_revision"] == "d6282a1e60734a21502993366816c0acb4397e48"
assert result["provenance"]["weather_input_mode"] == "MODEL_DEFAULT_CONSTANT_WEATHER"
assert any(item["code"] == "NUTRIENT_SOLUTION_NOT_MODELLED" for item in result["diagnostics"])
print("GreenLight pinned upstream runtime adapter smoke passed.")
print("Evidence boundary: constant-weather execution only; no Kenya/underwater calibration, nutrient-solution model, or canonical resource mapping is implied.")
