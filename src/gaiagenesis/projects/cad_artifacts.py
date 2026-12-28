"""Immutable, content-addressed CAD and solver-mesh artifact storage."""
from __future__ import annotations

import base64
import hashlib
import json
import re
import tempfile
import os
from pathlib import Path
from typing import Any
from gaiagenesis.projects.mesh_exchange import validate_solver_mesh

_ID = re.compile(r"^[a-z][a-z0-9_-]{2,63}$")
_MESH_FORMATS = {"msh": ".msh", "vtu": ".vtu", "abaqus_inp": ".inp"}
_MAX_ARTIFACT_BYTES = 20 * 1024 * 1024


def _decode(payload: Any, label: str) -> bytes:
    if not isinstance(payload, str) or not payload:
        raise ValueError(f"{label} must be a non-empty base64 string")
    try:
        raw = base64.b64decode(payload, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise ValueError(f"{label} is not valid base64") from exc
    if not raw or len(raw) > _MAX_ARTIFACT_BYTES:
        raise ValueError(f"{label} must be between 1 byte and {_MAX_ARTIFACT_BYTES} bytes")
    return raw


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".cad-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    except Exception:
        Path(name).unlink(missing_ok=True)
        raise


def persist_cad_artifacts(
    data_root: str | Path,
    project_id: str,
    component_id: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """Persist exact B-rep exchange and display/solver mesh files immutably.

    STEP is the authoritative neutral B-rep exchange artifact. STL is a derived
    tessellation. Optional solver meshes are retained byte-for-byte with their
    declared format, units and coordinate-system metadata; no solver semantics
    or mesh quality are inferred by this storage layer.
    """
    if not _ID.fullmatch(project_id) or not _ID.fullmatch(component_id):
        raise ValueError("Invalid project or component identifier")
    step = _decode(payload.get("step_base64"), "step_base64")
    stl = _decode(payload.get("stl_base64"), "stl_base64")
    if not step.lstrip().startswith(b"ISO-10303-21;"):
        raise ValueError("STEP artifact does not contain the ISO-10303-21 exchange-file signature")
    if len(stl) < 84:
        raise ValueError("Binary STL artifact is shorter than its 84-byte header and triangle-count prefix")
    kernel = payload.get("kernel")
    kernel_version = payload.get("kernel_version")
    input_hash = payload.get("input_sha256")
    if not isinstance(kernel, str) or not kernel or not isinstance(kernel_version, str) or not kernel_version:
        raise ValueError("kernel and kernel_version are required")
    if not isinstance(input_hash, str) or not re.fullmatch(r"[a-f0-9]{64}", input_hash):
        raise ValueError("input_sha256 must be a lowercase SHA-256 digest")
    step_hash = hashlib.sha256(step).hexdigest()
    stl_hash = hashlib.sha256(stl).hexdigest()
    mesh_record = None
    mesh = payload.get("solver_mesh")
    mesh_bytes = None
    if mesh is not None:
        if not isinstance(mesh, dict):
            raise ValueError("solver_mesh must be an object")
        mesh_format = mesh.get("format")
        if mesh_format not in _MESH_FORMATS:
            raise ValueError("solver_mesh.format must be one of msh, vtu or abaqus_inp")
        if mesh.get("units") not in ("m", "mm") or not isinstance(mesh.get("coordinate_system"), str) or not mesh["coordinate_system"]:
            raise ValueError("solver mesh units and coordinate_system are required")
        mesh_bytes = _decode(mesh.get("content_base64"), "solver_mesh.content_base64")
        mesh_validation = validate_solver_mesh(mesh_format, mesh_bytes)
        for field in ("node_count", "element_count"):
            declared = mesh.get(field)
            if declared is not None and declared != mesh_validation[field]:
                raise ValueError(f"solver_mesh.{field} does not match parsed mesh content")
        mesh_record = {
            "format": mesh_format,
            "filename": "solver_mesh" + _MESH_FORMATS[mesh_format],
            "units": mesh["units"],
            "coordinate_system": mesh["coordinate_system"],
            "sha256": hashlib.sha256(mesh_bytes).hexdigest(),
            "bytes": len(mesh_bytes),
            "element_order": mesh.get("element_order"),
            "element_count": mesh_validation["element_count"],
            "node_count": mesh_validation["node_count"],
            "producer": mesh.get("producer"),
            "producer_version": mesh.get("producer_version"),
            "status": mesh_validation["status"],
            "validation": mesh_validation,
        }
        for field in ("element_count", "node_count"):
            value = mesh_record[field]
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
                raise ValueError(f"solver_mesh.{field} must be a non-negative integer")
    artifact_hash = hashlib.sha256(
        (project_id + ":" + component_id + ":" + step_hash + stl_hash + (mesh_record["sha256"] if mesh_record else "") + input_hash).encode("ascii")
    ).hexdigest()
    manifest = {
        "contract": "gaiagenesis.cad-artifact/1.0",
        "artifact_id": "cad-" + artifact_hash[:24],
        "artifact_sha256": artifact_hash,
        "project_id": project_id,
        "component_id": component_id,
        "kernel": kernel,
        "kernel_version": kernel_version,
        "recipe_sha256": input_hash,
        "units": {"project": "m", "kernel": "mm", "step": "mm", "stl": "m"},
        "brep": {"filename": "model.step", "format": "STEP", "sha256": step_hash, "bytes": len(step), "role": "AUTHORITATIVE_NEUTRAL_BREP"},
        "display_mesh": {"filename": "display.stl", "format": "STL_BINARY", "sha256": stl_hash, "bytes": len(stl), "role": "DERIVED_TESSELLATION"},
        "solver_mesh": mesh_record,
        "maturity": "IMPLEMENTED",
        "solver_mesh_status": mesh_record["status"] if mesh_record else "NOT_PROVIDED",
        "limitations": [
            "STEP is stored as the neutral B-rep exchange; kernel-specific feature history and parametric constraints are not encoded by this artifact alone.",
            "STL is a derived tessellation and is not authoritative geometry.",
            "Optional solver mesh is stored byte-for-byte and its supported ASCII format/connectivity is checked; element quality, boundary groups, STEP consistency and solver suitability are not validated.",
        ],
    }
    root = Path(data_root).resolve() / project_id / "cad" / "artifacts" / artifact_hash
    root.mkdir(parents=True, exist_ok=True)
    files = {"model.step": step, "display.stl": stl}
    if mesh_bytes is not None:
        files[mesh_record["filename"]] = mesh_bytes
    for name, content in files.items():
        destination = root / name
        if destination.exists() and hashlib.sha256(destination.read_bytes()).hexdigest() != hashlib.sha256(content).hexdigest():
            raise RuntimeError("Content-addressed CAD artifact collision")
        if not destination.exists():
            _atomic_write(destination, content)
    manifest_bytes = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode("utf-8")
    manifest_path = root / "manifest.json"
    if not manifest_path.exists():
        _atomic_write(manifest_path, manifest_bytes)
    return {**manifest, "storage_relative_path": str(root.relative_to(Path(data_root).resolve()))}
