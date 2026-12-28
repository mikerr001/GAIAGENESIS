"""Small deterministic 2-D geometric constraint solver for parametric CAD sketches.

This solver is intentionally limited to point/line constraints. It is not a
substitute for the OpenCascade 3-D assembly or finite-element constraint solvers.
"""
from __future__ import annotations

import math
from typing import Any

_SUPPORTED = {"fixed", "coincident", "horizontal", "vertical", "distance", "horizontal_distance", "vertical_distance", "equal_length", "angle"}


def _finite(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number")
    return float(value)


def validate_sketch(sketch: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(sketch, dict) or sketch.get("contract_version") != "1.0":
        raise ValueError("Sketch contract_version 1.0 is required")
    if sketch.get("units") != "m":
        raise ValueError("Sketch coordinates and dimensions must use metres")
    points = sketch.get("points")
    if not isinstance(points, list) or len(points) < 1:
        raise ValueError("A sketch requires at least one point")
    point_ids = set()
    for point in points:
        if not isinstance(point, dict) or not isinstance(point.get("point_id"), str):
            raise ValueError("Each sketch point requires a point_id")
        if point["point_id"] in point_ids:
            raise ValueError("Sketch point IDs must be unique")
        point_ids.add(point["point_id"])
        _finite(point.get("x"), "point.x")
        _finite(point.get("y"), "point.y")
    segments = sketch.get("segments", [])
    if not isinstance(segments, list):
        raise ValueError("Sketch segments must be an array")
    segment_ids = set()
    for segment in segments:
        if not isinstance(segment, dict) or not isinstance(segment.get("segment_id"), str) or not segment["segment_id"]:
            raise ValueError("Each sketch segment requires a segment_id")
        if segment["segment_id"] in segment_ids:
            raise ValueError("Sketch segment IDs must be unique")
        segment_ids.add(segment["segment_id"])
        refs = segment.get("points")
        if not isinstance(refs, list) or len(refs) != 2 or refs[0] == refs[1] or any(ref not in point_ids for ref in refs):
            raise ValueError(f"Segment {segment['segment_id']} must reference two distinct existing points")
    constraints = sketch.get("constraints", [])
    if not isinstance(constraints, list):
        raise ValueError("Sketch constraints must be an array")
    constraint_ids = set()
    expected_points = {"fixed": 1, "coincident": 2, "horizontal": 2, "vertical": 2, "distance": 2, "horizontal_distance": 2, "vertical_distance": 2, "equal_length": 4, "angle": 3}
    for item in constraints:
        if not isinstance(item, dict) or item.get("type") not in _SUPPORTED:
            raise ValueError("Unsupported or malformed sketch constraint")
        constraint_id = item.get("constraint_id")
        if not isinstance(constraint_id, str) or not constraint_id or constraint_id in constraint_ids:
            raise ValueError("Constraint IDs must be non-empty and unique")
        constraint_ids.add(constraint_id)
        refs = item.get("points")
        if not isinstance(refs, list) or len(refs) != expected_points[item["type"]] or any(ref not in point_ids for ref in refs):
            raise ValueError(f"Constraint {constraint_id} has invalid point references")
        kind = item["type"]
        if kind == "fixed":
            value = item.get("value")
            if not isinstance(value, dict):
                raise ValueError("fixed constraint requires value {x, y}")
            _finite(value.get("x"), "fixed.x")
            _finite(value.get("y"), "fixed.y")
        elif kind in ("distance", "horizontal_distance", "vertical_distance"):
            value = _finite(item.get("value"), f"{kind}.value")
            if kind == "distance" and value <= 0:
                raise ValueError("distance constraint must be positive")
        elif kind == "angle":
            value = _finite(item.get("value"), "angle.value")
            if not -math.pi <= value <= math.pi:
                raise ValueError("angle constraint must be in radians between -pi and pi")
    return sketch


def _residuals(vector: list[float], ids: list[str], constraints: list[dict[str, Any]]) -> list[float]:
    index = {point_id: 2 * i for i, point_id in enumerate(ids)}
    def xy(point_id):
        i = index[point_id]
        return vector[i], vector[i + 1]
    residual = []
    for c in constraints:
        kind, refs = c["type"], c["points"]
        if kind == "fixed":
            x, y = xy(refs[0])
            residual.extend((x - c["value"]["x"], y - c["value"]["y"]))
        elif kind == "coincident":
            ax, ay = xy(refs[0]); bx, by = xy(refs[1])
            residual.extend((ax - bx, ay - by))
        elif kind in ("horizontal", "vertical", "distance", "horizontal_distance", "vertical_distance"):
            ax, ay = xy(refs[0]); bx, by = xy(refs[1])
            dx, dy = bx - ax, by - ay
            if kind == "horizontal": residual.append(dy)
            elif kind == "vertical": residual.append(dx)
            elif kind == "distance": residual.append(math.hypot(dx, dy) - c["value"])
            elif kind == "horizontal_distance": residual.append(dx - c["value"])
            else: residual.append(dy - c["value"])
        elif kind == "equal_length":
            ax, ay = xy(refs[0]); bx, by = xy(refs[1])
            cx, cy = xy(refs[2]); dx, dy = xy(refs[3])
            residual.append(math.hypot(bx - ax, by - ay) - math.hypot(dx - cx, dy - cy))
        elif kind == "angle":
            ax, ay = xy(refs[0]); bx, by = xy(refs[1]); cx, cy = xy(refs[2])
            a1 = math.atan2(ay - by, ax - bx); a2 = math.atan2(cy - by, cx - bx)
            delta = (a2 - a1 - c["value"] + math.pi) % (2 * math.pi) - math.pi
            residual.append(delta)
    return residual


def _jacobian(vector: list[float], ids: list[str], constraints: list[dict[str, Any]]) -> list[list[float]]:
    base = _residuals(vector, ids, constraints)
    matrix = [[0.0] * len(vector) for _ in base]
    step = 1e-7
    for column in range(len(vector)):
        shifted = vector.copy()
        shifted[column] += step
        values = _residuals(shifted, ids, constraints)
        for row in range(len(base)):
            matrix[row][column] = (values[row] - base[row]) / step
    return matrix


def _solve_linear(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(a[row][col]))
        if abs(a[pivot][col]) < 1e-18:
            raise ArithmeticError("singular normal equations")
        a[col], a[pivot] = a[pivot], a[col]
        scale = a[col][col]
        for j in range(col, n + 1): a[col][j] /= scale
        for row in range(n):
            if row == col: continue
            factor = a[row][col]
            for j in range(col, n + 1): a[row][j] -= factor * a[col][j]
    return [a[i][n] for i in range(n)]


def _rank(matrix: list[list[float]], columns: int) -> int:
    if not matrix: return 0
    a = [row[:] for row in matrix]
    rows, rank, col = len(a), 0, 0
    tolerance = 1e-8
    while rank < rows and col < columns:
        pivot = max(range(rank, rows), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) <= tolerance:
            col += 1
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        scale = a[rank][col]
        for j in range(col, columns): a[rank][j] /= scale
        for r in range(rows):
            if r == rank: continue
            factor = a[r][col]
            for j in range(col, columns): a[r][j] -= factor * a[rank][j]
        rank += 1; col += 1
    return rank


def solve_sketch(sketch: dict[str, Any], *, tolerance: float = 1e-8, max_iterations: int = 100) -> dict[str, Any]:
    """Solve point coordinates with damped Gauss-Newton and report remaining DOF."""
    validate_sketch(sketch)
    if not math.isfinite(tolerance) or tolerance <= 0 or not 1 <= max_iterations <= 1000:
        raise ValueError("Solver tolerance and iteration limit are invalid")
    ids = [point["point_id"] for point in sketch["points"]]
    vector = [coordinate for point in sketch["points"] for coordinate in (float(point["x"]), float(point["y"]))]
    constraints = sketch.get("constraints", [])
    if not constraints:
        return {"status": "UNDER_CONSTRAINED", "points": [{"point_id": ids[i], "x": vector[2*i], "y": vector[2*i+1]} for i in range(len(ids))], "residual_norm": 0.0, "max_residual": 0.0, "degrees_of_freedom": len(vector), "iterations": 0, "solver": "GAIAGENESIS_DAMPED_GAUSS_NEWTON_2D", "maturity": "IMPLEMENTED"}
    damping = 1e-6
    iterations = 0
    for iterations in range(1, max_iterations + 1):
        residual = _residuals(vector, ids, constraints)
        norm = math.sqrt(sum(value * value for value in residual))
        if max((abs(value) for value in residual), default=0.0) <= tolerance:
            break
        jac = _jacobian(vector, ids, constraints)
        columns = len(vector)
        normal = [[sum(row[i] * row[j] for row in jac) for j in range(columns)] for i in range(columns)]
        gradient = [sum(jac[row][i] * residual[row] for row in range(len(residual))) for i in range(columns)]
        for i in range(columns): normal[i][i] += damping
        try:
            delta = _solve_linear(normal, [-value for value in gradient])
        except ArithmeticError:
            damping *= 10
            continue
        candidate = [value + change for value, change in zip(vector, delta)]
        candidate_residual = _residuals(candidate, ids, constraints)
        candidate_norm = math.sqrt(sum(value * value for value in candidate_residual))
        if candidate_norm < norm:
            vector = candidate
            damping = max(damping / 3, 1e-12)
        else:
            damping = min(damping * 10, 1e12)
    residual = _residuals(vector, ids, constraints)
    max_residual = max((abs(value) for value in residual), default=0.0)
    jac = _jacobian(vector, ids, constraints)
    rank = _rank(jac, len(vector))
    dof = max(0, len(vector) - rank)
    status = "SOLVED" if max_residual <= tolerance and dof == 0 else "UNDER_CONSTRAINED" if max_residual <= tolerance else "OVER_CONSTRAINED_OR_UNSOLVED"
    return {
        "status": status,
        "points": [{"point_id": ids[i], "x": vector[2*i], "y": vector[2*i+1]} for i in range(len(ids))],
        "residual_norm": math.sqrt(sum(value * value for value in residual)),
        "max_residual": max_residual,
        "constraint_count": len(constraints),
        "degrees_of_freedom": dof,
        "jacobian_rank": rank,
        "iterations": iterations,
        "tolerance": tolerance,
        "solver": "GAIAGENESIS_DAMPED_GAUSS_NEWTON_2D",
        "maturity": "IMPLEMENTED",
        "limitations": ["2-D point and line constraints only.", "Numerical finite-difference Jacobian; no symbolic derivatives.", "Does not solve 3-D assembly mates or certify CAD geometry quality."]
    }
