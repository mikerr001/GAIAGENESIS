from __future__ import annotations

import sys
from pathlib import Path

from gaiagenesis.adapters.process import ProcessAdapter

ROOT = Path(__file__).resolve().parents[1]
FORCING = [
    {
        "t": day,
        "TEMP": 21.0 + 0.2 * (day - 14),
        "RH": 65.0,
        "PPFD": 350.0,
        "CO2": 420.0,
        "H": 12.0,
        "P_ATM": 101.3,
    }
    for day in range(14, 21)
]
request = {
    "contract_version": "1.0.0",
    "run_id": "energy-cascade-ami-runtime-smoke",
    "params": {
        "config": {
            "scenario_id": "cea_lettuce_ami_exploratory",
            "forcing": FORCING,
            "initial_total_crop_biomass_native": 0.0,
            "canopy_closure_diagnostic_days": 22.0,
        }
    },
}
adapter = ProcessAdapter(
    adapter_id="energy-cascade-ami",
    adapter_version="0.1.0",
    command=(sys.executable, "adapters/energy-cascade/runner.py"),
    timeout_seconds=300,
    cwd=ROOT,
)
result = adapter.run(request)
assert result["run_id"] == request["run_id"]
assert result["result"]["engine"] == "Energy Cascade Models"
assert result["result"]["row_count"] == len(FORCING)
assert result["result"]["canonical_resource_mapping"] == "DISABLED_PENDING_EQUATION_AND_UNIT_AUDIT"
assert result["provenance"]["source_revision"] == "c0f5f3e890732ac1416ec8bbb1eb90e444e81e90"
assert result["provenance"]["execution_profile"] == "ARCH_EXPLORE"
assert all("DOP" in row and "DTR" in row for row in result["result"]["native_outputs"])
print("Energy Cascade AMI subprocess adapter smoke passed:", result["result"]["row_count"], "daily rows.")
print("Evidence boundary: execution only; no unit mapping, calibration, hydroponic nutrient uptake, or scenario validation is implied.")
