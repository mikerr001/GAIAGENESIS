"""Versioned assembly definitions with validated rigid-body placements and mates."""
from __future__ import annotations

import math
from typing import Any

_MATE_TYPES = {"fixed", "coincident", "concentric", "parallel", "distance", "angle"}


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return float(value)


def validate_transform(transform: Any, label: str = "transform") -> list[list[float]]:
    if not isinstance(transform, list) or len(transform) != 4 or any(not isinstance(row, list) or len(row) != 4 for row in transform):
        raise ValueError(f"{label} must be a 4x4 homogeneous transform")
    matrix = [[_number(value, label) for value in row] for row in transform]
    if any(abs(matrix[3][i] - expected) > 1e-9 for i, expected in enumerate((0.0, 0.0, 0.0, 1.0))):
        raise ValueError(f"{label} must have homogeneous last row [0, 0, 0, 1]")
    rotation = [row[:3] for row in matrix[:3]]
    for i in range(3):
        for j in range(3):
            dot = sum(rotation[k][i] * rotation[k][j] for k in range(3))
            if abs(dot - (1.0 if i == j else 0.0)) > 1e-6:
                raise ValueError(f"{label} rotation must be orthonormal")
    determinant = (
        rotation[0][0] * (rotation[1][1] * rotation[2][2] - rotation[1][2] * rotation[2][1])
        - rotation[0][1] * (rotation[1][0] * rotation[2][2] - rotation[1][2] * rotation[2][0])
        + rotation[0][2] * (rotation[1][0] * rotation[2][1] - rotation[1][1] * rotation[2][0])
    )
    if abs(determinant - 1.0) > 1e-6:
        raise ValueError(f"{label} rotation must be proper (determinant +1)")
    return matrix


def validate_assembly(assembly: dict[str, Any], component_ids: set[str]) -> dict[str, Any]:
    if not isinstance(assembly, dict) or assembly.get("contract_version") != "1.0":
        raise ValueError("Assembly contract_version 1.0 is required")
    if assembly.get("units") != "m":
        raise ValueError("Assembly placements and mate dimensions must use metres")
    placements = assembly.get("placements")
    if not isinstance(placements, list) or not placements:
        raise ValueError("Assembly requires at least one component placement")
    placed = set()
    for item in placements:
        if not isinstance(item, dict) or item.get("component_id") not in component_ids:
            raise ValueError("Assembly placement references an unknown component")
        component_id = item["component_id"]
        if component_id in placed:
            raise ValueError("A component may appear only once in an assembly definition")
        placed.add(component_id)
        item["transform"] = validate_transform(item.get("transform"), f"placement {component_id}")
    mates = assembly.get("mates", [])
    if not isinstance(mates, list):
        raise ValueError("Assembly mates must be an array")
    mate_ids = set()
    for mate in mates:
        if not isinstance(mate, dict) or mate.get("type") not in _MATE_TYPES:
            raise ValueError("Unsupported or malformed assembly mate")
        mate_id = mate.get("mate_id")
        if not isinstance(mate_id, str) or not mate_id or mate_id in mate_ids:
            raise ValueError("Assembly mate IDs must be non-empty and unique")
        mate_ids.add(mate_id)
        refs = mate.get("components")
        if not isinstance(refs, list) or len(refs) != 2 or refs[0] == refs[1] or any(ref not in placed for ref in refs):
            raise ValueError(f"Mate {mate_id} must reference two distinct placed components")
        if mate["type"] in ("distance", "angle"):
            value = _number(mate.get("value"), f"mate {mate_id} value")
            if mate["type"] == "distance" and value < 0:
                raise ValueError("Assembly distance mate cannot be negative")
            if mate["type"] == "angle" and not -math.pi <= value <= math.pi:
                raise ValueError("Assembly angle mate must be in radians between -pi and pi")
        frames = mate.get("local_frames")
        if frames is not None:
            if not isinstance(frames, list) or len(frames) != 2:
                raise ValueError(f"Mate {mate_id} local_frames must contain two transforms")
            mate["local_frames"] = [validate_transform(frame, f"mate {mate_id} local frame") for frame in frames]
    return {
        "contract_version": "1.0",
        "units": "m",
        "placements": placements,
        "mates": mates,
        "maturity": "IMPLEMENTED",
        "solver_status": "NOT_IMPLEMENTED_3D_ASSEMBLY_CONSTRAINT_SOLVER",
        "limitations": [
            "Rigid-body placement matrices are validated; mate constraints are stored but not solved.",
            "No interference detection, contact, tolerance stack-up, kinematic motion or structural analysis is performed.",
        ],
    }
