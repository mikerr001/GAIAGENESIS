"""Registered empirical analysis adapter for measured CCMP1629 Series 4A data."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request
from gaiagenesis.research.bcodmo_series4a import analyze_bcodmo_series4a

ADAPTER_ID = "CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1"
ADAPTER_VERSION = "0.1.0"


def execute_request(request: dict) -> dict:
    validate_request(request)
    if request["params"] != {}:
        raise ValueError("CCMP1629 Series 4A adapter accepts no user parameters; it uses pinned repository datasets.")
    repository_root = Path.cwd().resolve()
    raw_dir = repository_root / "data" / "raw" / "research"
    if not raw_dir.is_dir():
        raise FileNotFoundError("Approved BCO-DMO raw datasets are not present in the repository workspace.")
    with tempfile.TemporaryDirectory(prefix="gaiagenesis-ccmp1629-") as temporary:
        summary = analyze_bcodmo_series4a(raw_dir, temporary)
        output = Path(temporary)
        fit = json.loads((output / "ccmp1629_empirical_growth_fit.json").read_text(encoding="utf-8"))
        quality = json.loads((output / "series4a_quality_report.json").read_text(encoding="utf-8"))
        lc3_summary = json.loads((output / "ccmp1629_lc3_summary.json").read_text(encoding="utf-8"))
    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": "success",
        "result": {
            "fit": fit,
            "dataset_quality": quality,
            "photophysiology_summary": lc3_summary,
            "execution_summary": summary,
        },
        "diagnostics": [
            {
                "severity": "warning",
                "code": "EMPIRICAL_RESPONSE_SURFACE_ONLY",
                "message": "Additive categorical treatment response fitted to CCMP1629 Series 4A observations; not a mechanistic physiology model.",
            },
            {
                "severity": "warning",
                "code": "WITHIN_EXPERIMENT_HOLDOUT_ONLY",
                "message": "Holdout uses tube replicates from the same experiment; independent experiment validation has not been performed.",
            },
        ],
        "provenance": {
            "adapter_id": ADAPTER_ID,
            "adapter_version": ADAPTER_VERSION,
            "upstream_status": "not_applicable",
            "model_maturity": "TESTED",
            "execution_profile": "ARCH_EXPLORE",
            "evidence_status": "NOT_ASSESSED",
            "source_dois": [
                "10.26008/1912/bco-dmo.807327.1",
                "10.26008/1912/bco-dmo.807402.1",
                "10.26008/1912/bco-dmo.807026.1",
                "10.26008/1912/bco-dmo.807010.1",
                "10.26008/1912/bco-dmo.806998.1",
                "10.26008/1912/bco-dmo.808174.1",
            ],
            "raw_dataset_sha256": {
                item["dataset_id"]: item["sha256"] for item in quality["records"]
            },
        },
    }


def main() -> int:
    try:
        response = execute_request(json.load(sys.stdin))
        sys.stdout.write(json.dumps(response, sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        sys.stderr.write(f"CCMP1629 Series 4A adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
