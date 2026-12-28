"""Fail-closed subprocess adapter for user-supplied AquaCrop v7.3 project packages."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import traceback
from pathlib import Path
from typing import Any, Callable

from gaiagenesis.adapters.contracts import CONTRACT_VERSION, validate_request

SOURCE_REVISION = "0e653273fff32fdba01c4555a5f6e21adc707094"
SOURCE_REPOSITORY = "https://github.com/KUL-RSDA/AquaCrop"
MAX_INPUT_FILES = 5000
MAX_INPUT_BYTES = 500 * 1024 * 1024


def _validate_config(config: Any) -> dict[str, Any]:
    required = {"scenario_id", "project_package", "timeout_seconds"}
    if not isinstance(config, dict) or set(config) != required:
        raise ValueError(f"AquaCrop config fields must be exactly {sorted(required)}.")
    if config["scenario_id"] != "aquacrop_project_package":
        raise ValueError("Only an imported AquaCrop project-package scenario is admitted.")
    relative = config["project_package"]
    if not isinstance(relative, str) or not relative.strip():
        raise ValueError("project_package must be a non-empty workspace-relative path.")
    rel = Path(relative)
    if rel.is_absolute() or any(part in {"", ".", ".."} for part in rel.parts):
        raise ValueError("project_package must be a clean relative path without traversal segments.")
    timeout = config["timeout_seconds"]
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not 1 <= timeout <= 3600:
        raise ValueError("timeout_seconds must be an integer from 1 to 3600.")
    return {"scenario_id": config["scenario_id"], "project_package": rel.as_posix(), "timeout_seconds": timeout}


def _workspace_root(root: Path) -> Path:
    configured = os.environ.get("GAIAGENESIS_WORKSPACE")
    workspace = Path(configured).expanduser() if configured else root / "data" / "workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    return workspace.resolve()


def _safe_package(workspace: Path, relative: str) -> Path:
    package = workspace / relative
    cursor = workspace
    for part in Path(relative).parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError("Symlinks are not permitted in AquaCrop project package paths.")
    resolved = package.resolve()
    if not resolved.is_relative_to(workspace) or resolved == workspace or not resolved.is_dir():
        raise ValueError("AquaCrop project package must be an existing directory inside the workspace.")
    return resolved


def _executable(root: Path) -> Path:
    configured = os.environ.get("GAIAGENESIS_AQUACROP_EXECUTABLE")
    if configured:
        executable = Path(configured).expanduser().resolve()
    else:
        name = "aquacrop.exe" if os.name == "nt" else "aquacrop"
        executable = (root / "tools" / "aquacrop" / "src" / name).resolve()
    if not executable.is_file():
        raise RuntimeError(
            "AquaCrop executable is not available. Build the pinned v7.3 source with GNU Fortran "
            "or set GAIAGENESIS_AQUACROP_EXECUTABLE to a compatible AquaCrop v7.3 executable."
        )
    if os.name != "nt" and not os.access(executable, os.X_OK):
        raise RuntimeError("AquaCrop executable is not marked executable.")
    return executable


def _validate_project_references(package: Path, list_file: Path) -> None:
    entries = [line.strip() for line in list_file.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if not entries:
        raise ValueError("AquaCrop ListProjects.txt contains no project entries.")
    for entry in entries:
        if Path(entry).name != entry or "/" in entry or "\\" in entry or not entry.upper().endswith(".PRM"):
            raise ValueError(f"Unsafe AquaCrop project-list entry: {entry!r}")
        prm = package / "LIST" / entry
        if prm.is_symlink() or not prm.is_file():
            raise ValueError(f"AquaCrop project file is missing or unsafe: {entry}")
        text = prm.read_text(encoding="utf-8-sig", errors="replace")
        if "../" in text or "..\\" in text or re.search(r"(?m)^\s*(?:[A-Za-z]:[\\/]|/|\\\\)", text):
            raise ValueError(f"AquaCrop project {entry} contains an absolute or parent-traversal file path.")


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _input_manifest(package: Path) -> tuple[str, int, int]:
    digest = hashlib.sha256()
    count = 0
    total = 0
    for path in sorted(package.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symlinks are not permitted inside AquaCrop project packages.")
        if not path.is_file():
            continue
        relative = path.relative_to(package)
        if relative.parts and relative.parts[0] in {"OUTP", "OUTP_REF"}:
            continue
        if relative.parts[0] == ".git":
            continue
        count += 1
        size = path.stat().st_size
        total += size
        if count > MAX_INPUT_FILES or total > MAX_INPUT_BYTES:
            raise ValueError("AquaCrop project package exceeds the input file-count or size limit.")
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(_hash_file(path)))
    if count == 0:
        raise ValueError("AquaCrop project package contains no input files.")
    return digest.hexdigest(), count, total


def _run_process(executable: Path, package: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(executable)],
        cwd=str(package),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
        shell=False,
    )


def execute_request(
    request: dict[str, Any],
    process_runner: Callable[[Path, Path, int], subprocess.CompletedProcess[str]] | None = None,
) -> dict[str, Any]:
    validate_request(request)
    if set(request["params"]) != {"config"}:
        raise ValueError("AquaCrop adapter params must contain only config.")
    config = _validate_config(request["params"]["config"])
    root = Path(__file__).resolve().parents[2]
    workspace = _workspace_root(root)
    package = _safe_package(workspace, config["project_package"])
    list_file = package / "LIST" / "ListProjects.txt"
    output_dir = package / "OUTP"
    if not list_file.is_file() or not list_file.read_text(encoding="utf-8-sig").strip():
        raise ValueError("AquaCrop package must contain LIST/ListProjects.txt with at least one project.")
    _validate_project_references(package, list_file)
    if output_dir.is_symlink():
        raise ValueError("AquaCrop OUTP path cannot be a symlink.")
    if not output_dir.exists():
        output_dir.mkdir(parents=True)
    if not output_dir.is_dir():
        raise ValueError("AquaCrop OUTP path must be a directory.")
    input_hash, input_count, input_bytes = _input_manifest(package)
    executable = _executable(root)
    executable_hash = _hash_file(executable)

    for stale in output_dir.glob("*.OUT"):
        if stale.is_symlink():
            raise ValueError("AquaCrop output directory cannot contain symlinks.")
        stale.unlink()

    completed = (process_runner or _run_process)(executable, package, config["timeout_seconds"])
    if completed.returncode != 0:
        raise RuntimeError(
            f"AquaCrop exited with code {completed.returncode}; "
            f"stderr={completed.stderr[-3000:]}; stdout={completed.stdout[-1000:]}"
        )

    outputs = []
    for path in sorted(output_dir.glob("*.OUT")):
        if path.is_symlink() or not path.is_file():
            raise RuntimeError("AquaCrop produced an unsafe output entry.")
        outputs.append({
            "path": path.relative_to(package).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": _hash_file(path),
        })
    if not outputs:
        raise RuntimeError("AquaCrop completed without producing any .OUT result files.")
    output_digest = hashlib.sha256(
        json.dumps(outputs, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    return {
        "contract_version": CONTRACT_VERSION,
        "run_id": request["run_id"],
        "status": "success",
        "result": {
            "engine": "AquaCrop",
            "model_id": "FAO_AQUACROP_V7_3",
            "scenario_id": config["scenario_id"],
            "project_package": config["project_package"],
            "native_output_count": len(outputs),
            "native_output_files": outputs,
            "canonical_resource_mapping": "DISABLED_PENDING_NATIVE_OUTPUT_PARSER_AND_UNIT_AUDIT",
        },
        "diagnostics": [
            {"severity": "warning", "code": "FIELD_SOIL_CROP_MODEL", "message": "AquaCrop is a soil-crop-water field model; it is not a hydroponic or underwater root-zone model."},
            {"severity": "warning", "code": "NATIVE_OUTPUTS_NOT_PARSED", "message": "Native .OUT files are returned as hashed artefacts; no crop biomass, evapotranspiration or nutrient fluxes are inferred."},
            {"severity": "warning", "code": "KENYA_SCENARIO_NOT_VALIDATED", "message": "Running a user project package does not establish Kenyan ASAL calibration or validation."},
        ],
        "provenance": {
            "adapter_id": "aquacrop",
            "adapter_version": "0.1.0",
            "upstream_status": "pending_admission",
            "source_repository": SOURCE_REPOSITORY,
            "source_revision": SOURCE_REVISION,
            "source_license": "BSD-3-Clause",
            "executable_sha256": executable_hash,
            "input_package_sha256": input_hash,
            "input_file_count": input_count,
            "input_bytes": input_bytes,
            "output_manifest_sha256": output_digest,
            "model_maturity": "IMPLEMENTED",
            "evidence_status": "NOT_ASSESSED",
            "execution_profile": "ARCH_EXPLORE",
            "model_scope": "AquaCrop v7.3 field soil-crop-water project execution",
        },
    }


def main() -> int:
    try:
        result = execute_request(json.load(sys.stdin))
        sys.stdout.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
        return 0
    except Exception as exc:
        traceback.print_exc(file=sys.stderr)
        sys.stderr.write(f"AquaCrop adapter failed closed: {type(exc).__name__}: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
