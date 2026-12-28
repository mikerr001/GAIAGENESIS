"""Optional, isolated adapter for the pinned GreenLight greenhouse/tomato model.

Native outputs are preserved. No canonical C/N/P/O/H2O fluxes are inferred.
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import traceback
from pathlib import Path
from typing import Any, Callable

from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request

SOURCE_REVISION = "d6282a1e60734a21502993366816c0acb4397e48"
SOURCE_REPOSITORY = "https://github.com/davkat1/GreenLight"
PROFILES = {
    "katzin_2021_greenhouse_tomato": "katzin_2021/definition/main_katzin_2021.json",
    "vanthoor_2011_standalone_tomato": "katzin_2021/definition/vanthoor_2011/main_vanthoor_crop.json",
}
MAX_WEATHER_BYTES = 50 * 1024 * 1024


def _validate_config(value: Any) -> dict[str, Any]:
    required = {"scenario_id", "model_profile", "weather_file", "simulation_days", "timeout_seconds"}
    if not isinstance(value, dict) or set(value) != required:
        raise ValueError(f"GreenLight config fields must be exactly {sorted(required)}.")
    if value["scenario_id"] != "greenlight_tomato_exploratory":
        raise ValueError("Only the explicitly exploratory GreenLight tomato profile is admitted.")
    profile = value["model_profile"]
    if profile not in PROFILES:
        raise ValueError(f"model_profile must be one of {sorted(PROFILES)}.")
    relative = value["weather_file"]
    if relative is None:
        normalized_weather = None
    else:
        if not isinstance(relative, str) or not relative.strip():
            raise ValueError("weather_file must be null or a workspace-relative CSV path.")
        rel = Path(relative)
        if rel.is_absolute() or any(part in {"", ".", ".."} for part in rel.parts) or rel.suffix.lower() != ".csv":
            raise ValueError("weather_file must be null or a clean workspace-relative .csv path.")
        normalized_weather = rel.as_posix()
    days = value["simulation_days"]
    if isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= 365:
        raise ValueError("simulation_days must be an integer from 1 to 365.")
    timeout = value["timeout_seconds"]
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 3600:
        raise ValueError("timeout_seconds must be an integer from 1 to 3600.")
    return {
        "scenario_id": value["scenario_id"],
        "model_profile": profile,
        "weather_file": normalized_weather,
        "simulation_days": days,
        "timeout_seconds": timeout,
    }


def _workspace(root: Path) -> Path:
    configured = os.environ.get("GAIAGENESIS_WORKSPACE")
    path = Path(configured).expanduser() if configured else root / "data" / "workspace"
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def _safe_weather(workspace: Path, relative: str) -> Path:
    cursor = workspace
    for part in Path(relative).parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError("Symlinks are not permitted in GreenLight weather input paths.")
    path = cursor.resolve()
    if not path.is_relative_to(workspace) or not path.is_file():
        raise ValueError("weather_file must identify an existing CSV inside GAIAGENESIS_WORKSPACE.")
    if path.stat().st_size == 0 or path.stat().st_size > MAX_WEATHER_BYTES:
        raise ValueError("Weather CSV must be non-empty and no larger than 50 MiB.")
    return path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_output(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if len(rows) < 5:
        raise ValueError("GreenLight output must contain three metadata rows and at least two numeric rows.")
    columns, descriptions, units = rows[:3]
    if not columns or columns[0] != "Time" or len(descriptions) != len(columns) or len(units) != len(columns):
        raise ValueError("GreenLight output header, description and unit rows are inconsistent.")
    numeric_rows = []
    for index, row in enumerate(rows[3:], start=4):
        if len(row) != len(columns):
            raise ValueError(f"GreenLight output row {index} has an inconsistent column count.")
        parsed = []
        for column, raw in zip(columns, row):
            try:
                number = float(raw)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"GreenLight output contains non-numeric value in {column!r}.") from exc
            if not math.isfinite(number):
                raise ValueError(f"GreenLight output contains non-finite value in {column!r}.")
            parsed.append(number)
        numeric_rows.append(parsed)
    times = [row[0] for row in numeric_rows]
    if len(times) < 2 or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("GreenLight output Time values must be strictly increasing with at least two rows.")
    return {
        "row_count": len(numeric_rows),
        "columns": [
            {"name": name, "description": desc, "native_unit": unit}
            for name, desc, unit in zip(columns, descriptions, units)
        ],
        "time_native_unit": units[0],
        "time_start": times[0],
        "time_end": times[-1],
    }


def _run_model(config: dict[str, Any]) -> dict[str, Any]:
    try:
        import greenlight
    except ImportError as exc:
        raise RuntimeError(
            "GreenLight runtime is not installed. Install adapters/greenlight/requirements.txt "
            "together with the pinned tools/greenlight checkout in an isolated Python environment."
        ) from exc

    root = Path(__file__).resolve().parents[2]
    models = root / "tools" / "greenlight" / "greenlight" / "models"
    definition = models / PROFILES[config["model_profile"]]
    if not definition.is_file():
        raise RuntimeError("Pinned GreenLight model definitions are not initialised.")
    workspace = _workspace(root)
    weather = _safe_weather(workspace, config["weather_file"]) if config["weather_file"] else None

    run_id = config["run_id"]
    if not isinstance(run_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", run_id):
        raise ValueError("run_id must be a safe 1-80 character artifact identifier.")
    run_root = workspace / "greenlight_runs"
    run_root.mkdir(parents=True, exist_ok=True)
    if run_root.is_symlink():
        raise ValueError("GreenLight run directory cannot be a symlink.")
    output_dir = run_root / run_id
    if output_dir.exists() or output_dir.is_symlink():
        raise RuntimeError("GreenLight run output already exists; refusing to overwrite.")
    output_dir.mkdir()
    output_file = output_dir / "simulation.csv"

    prompt = [
        definition.relative_to(models).as_posix(),
        {"options": {"t_start": "0", "t_end": str(config["simulation_days"] * 86400)}},
    ]
    if weather is not None:
        prompt.append(str(weather))
    model = greenlight.GreenLight(
        base_path=str(models),
        input_prompt=prompt,
        output_path=str(output_file),
    )
    model.load()
    model.solve()
    model.save()
    if not output_file.is_file():
        raise RuntimeError("GreenLight completed without writing its requested simulation CSV.")
    parsed = _read_output(output_file)
    return {
        "output_relative_path": output_file.relative_to(workspace).as_posix(),
        "output_sha256": _sha256(output_file),
        "output_size_bytes": output_file.stat().st_size,
        **parsed,
    }


def execute_request(
    request: dict[str, Any],
    simulation_runner: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    validate_request(request)
    if set(request["params"]) != {"config"}:
        raise ValueError("GreenLight adapter params must contain only config.")
    config = _validate_config(request["params"]["config"])
    workspace = _workspace(Path(__file__).resolve().parents[2])
    weather = _safe_weather(workspace, config["weather_file"]) if config["weather_file"] else None
    execution_config = {**config, "run_id": request["run_id"]}
    result = (simulation_runner or _run_model)(execution_config)

    required_result = {"row_count", "columns", "time_start", "time_end"}
    if not isinstance(result, dict) or not required_result <= set(result):
        raise ValueError("GreenLight simulation runner returned an incomplete result.")
    if isinstance(result["row_count"], bool) or not isinstance(result["row_count"], int) or result["row_count"] < 2:
        raise ValueError("GreenLight simulation must return at least two output rows.")
    if not isinstance(result["columns"], list) or not result["columns"]:
        raise ValueError("GreenLight simulation must return native column metadata.")
    if not all(isinstance(c, dict) and {"name", "description", "native_unit"} <= set(c) for c in result["columns"]):
        raise ValueError("GreenLight native column metadata is malformed.")
    if not all(isinstance(result[k], (int, float)) and math.isfinite(result[k]) for k in ("time_start", "time_end")):
        raise ValueError("GreenLight time range must be finite.")
    if result["time_end"] <= result["time_start"]:
        raise ValueError("GreenLight time range must be strictly increasing.")

    input_hash = _sha256(weather) if weather is not None else "NO_EXTERNAL_WEATHER_FILE_CONSTANT_MODEL_DEFAULTS"
    native_output = dict(result)
    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": "success",
        "result": {
            "engine": "GreenLight",
            "model_id": config["model_profile"].upper(),
            "scenario_id": config["scenario_id"],
            "time_basis": "native_seconds",
            "simulation_days_requested": config["simulation_days"],
            "native_output": native_output,
            "canonical_resource_mapping": "DISABLED_PENDING_EQUATION_UNIT_AND_AREA_BASIS_AUDIT",
        },
        "diagnostics": [
            {"severity": "warning", "code": "ARCH_EXPLORE_ONLY", "message": "Execution of the pinned literature-based model is not calibration or validation for the selected scenario."},
            {"severity": "warning", "code": "TOMATO_MODEL_ONLY", "message": "The selected crop parameterisation is tomato; it must not be relabelled as lettuce, algae or a generic crop."},
            {"severity": "warning", "code": "WEATHER_PROVENANCE_REQUIRED", "message": "Weather CSV provenance and representativeness must be independently assessed; the upstream reference dataset is Dutch."},
            {"severity": "warning", "code": "NUTRIENT_SOLUTION_NOT_MODELLED", "message": "This model does not provide an explicit hydroponic nutrient-solution N/P uptake and depletion subsystem."},
            {"severity": "warning", "code": "CANONICAL_MAPPING_DISABLED", "message": "Native outputs are preserved with native units; no canonical C/N/P/O/H2O fluxes are emitted."},
        ],
        "provenance": {
            "adapter_id": "greenlight-tomato",
            "adapter_version": "0.1.0",
            "upstream_status": "admitted_optional_candidate",
            "source_repository": SOURCE_REPOSITORY,
            "source_revision": SOURCE_REVISION,
            "source_license": "BSD-3-Clause-Clear",
            "input_weather_sha256": input_hash,
            "weather_input_mode": "EXTERNAL_WORKSPACE_CSV" if weather is not None else "MODEL_DEFAULT_CONSTANT_WEATHER",
            "model_profile": config["model_profile"],
            "model_maturity": "IMPLEMENTED",
            "evidence_status": "NOT_ASSESSED",
            "execution_profile": "ARCH_EXPLORE",
        },
    }


def main() -> int:
    try:
        request = json.load(sys.stdin)
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            result = execute_request(request)
        chatter = captured.getvalue()
        if chatter:
            sys.stderr.write("GreenLight runtime output:\n" + chatter)
        sys.stdout.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        traceback.print_exc(file=sys.stderr)
        sys.stderr.write(f"GreenLight adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
