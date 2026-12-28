from __future__ import annotations

import sys
from pathlib import Path

from gaiagenesis.adapters.process import ProcessAdapter

ROOT = Path(__file__).resolve().parents[1]
request = {
    "contract_version": "1.0.0",
    "run_id": "aquacrop-v73-project-adapter-smoke",
    "params": {
        "config": {
            "scenario_id": "aquacrop_project_package",
            "project_package": "aquacrop_projects/upstream_ottawa",
            "timeout_seconds": 900,
        }
    },
}
adapter = ProcessAdapter(
    adapter_id="aquacrop",
    adapter_version="0.1.0",
    command=(sys.executable, "adapters/aquacrop/runner.py"),
    timeout_seconds=1000,
    cwd=ROOT,
)
result = adapter.run(request)
assert result["run_id"] == request["run_id"]
assert result["result"]["engine"] == "AquaCrop"
assert result["result"]["model_id"] == "FAO_AQUACROP_V7_3"
assert result["result"]["native_output_count"] > 0
assert result["provenance"]["source_revision"] == "0e653273fff32fdba01c4555a5f6e21adc707094"
assert result["result"]["canonical_resource_mapping"] == "DISABLED_PENDING_NATIVE_OUTPUT_PARSER_AND_UNIT_AUDIT"
print("AquaCrop v7.3 GAIAGENESIS subprocess adapter passed:", result["result"]["native_output_count"], "native output files.")
