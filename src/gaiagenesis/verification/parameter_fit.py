"""Bounded least-squares fitting for caller-supplied deterministic predictors."""
from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import Any

from gaiagenesis.core.errors import ModelInputError


def _finite(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ModelInputError(f"{label} must be finite numeric data.")
    return float(value)


def _predict(fn, params, count):
    try:
        values = list(fn(dict(params)))
    except Exception as exc:
        raise ModelInputError(f"Prediction function failed: {type(exc).__name__}: {exc}") from exc
    if len(values) != count:
        raise ModelInputError(f"Prediction function returned {len(values)} values; expected {count}.")
    return [_finite(v, f"prediction[{i}]") for i, v in enumerate(values)]


def _jacobian(fn, params, specs, baseline, relative_step):
    columns = []
    for spec in specs:
        name = spec["parameter_id"]
        current = params[name]
        step = max(abs(current) * relative_step, (spec["upper"] - spec["lower"]) * relative_step, 1e-8)
        candidate = min(spec["upper"], current + step)
        if candidate == current:
            candidate = max(spec["lower"], current - step)
        if candidate == current:
            raise ModelInputError(f"Parameter {name!r} cannot be perturbed inside its bounds.")
        shifted = dict(params)
        shifted[name] = candidate
        values = _predict(fn, shifted, len(baseline))
        columns.append([(values[i] - baseline[i]) / (candidate - current) for i in range(len(baseline))])
    return [[columns[j][i] for j in range(len(columns))] for i in range(len(baseline))]


def _solve(matrix, rhs):
    n = len(rhs)
    a = [list(matrix[i]) + [rhs[i]] for i in range(n)]
    scale = max((abs(v) for row in matrix for v in row), default=0.0)
    threshold = max(1e-15, scale * 1e-14)
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(a[row][col]))
        if abs(a[pivot][col]) <= threshold:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        for j in range(col, n + 1):
            a[col][j] /= divisor
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            for j in range(col, n + 1):
                a[row][j] -= factor * a[col][j]
    return [a[i][n] for i in range(n)]


def _rank(matrix):
    if not matrix or not matrix[0]:
        return 0
    a = [list(row) for row in matrix]
    rows, cols = len(a), len(a[0])
    scale = max((abs(v) for row in a for v in row), default=0.0)
    threshold = max(1e-14, scale * 1e-10)
    pivot_row = 0
    for col in range(cols):
        if pivot_row >= rows:
            break
        pivot = max(range(pivot_row, rows), key=lambda row: abs(a[row][col]))
        if abs(a[pivot][col]) <= threshold:
            continue
        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        divisor = a[pivot_row][col]
        for j in range(col, cols):
            a[pivot_row][j] /= divisor
        for row in range(rows):
            if row == pivot_row:
                continue
            factor = a[row][col]
            for j in range(col, cols):
                a[row][j] -= factor * a[pivot_row][j]
        pivot_row += 1
    return pivot_row


def fit_bounded_least_squares(
    observed: Sequence[float],
    predictor: Callable[[dict[str, float]], Sequence[float]],
    parameters: Sequence[dict[str, Any]],
    *,
    max_iterations: int = 100,
    tolerance: float = 1e-8,
    finite_difference_step: float = 1e-5,
) -> dict[str, Any]:
    """Fit box-bounded parameters with damped Gauss-Newton.

    Each parameter has parameter_id, initial, lower and upper. The predictor
    returns one value per observation. This is a numerical utility, not a
    scientific maturity gate.
    """
    y = [_finite(v, f"observed[{i}]") for i, v in enumerate(observed)]
    if len(y) < 2:
        raise ModelInputError("At least two observations are required.")
    if not isinstance(parameters, (list, tuple)) or not parameters:
        raise ModelInputError("parameters must be a non-empty sequence.")
    if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or not 1 <= max_iterations <= 1000:
        raise ModelInputError("max_iterations must be an integer between 1 and 1000.")
    tolerance = _finite(tolerance, "tolerance")
    finite_difference_step = _finite(finite_difference_step, "finite_difference_step")
    if tolerance <= 0 or finite_difference_step <= 0:
        raise ModelInputError("tolerance and finite_difference_step must be positive.")
    specs = []
    seen = set()
    for i, item in enumerate(parameters):
        if not isinstance(item, dict) or set(item) != {"parameter_id", "initial", "lower", "upper"}:
            raise ModelInputError(f"parameters[{i}] must contain parameter_id, initial, lower and upper.")
        name = item["parameter_id"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ModelInputError(f"parameters[{i}].parameter_id must be unique and non-empty.")
        seen.add(name)
        lower, upper, initial = (_finite(item[k], f"{name}.{k}") for k in ("lower", "upper", "initial"))
        if lower >= upper or not lower <= initial <= upper:
            raise ModelInputError(f"Parameter {name!r} requires lower < upper and initial within bounds.")
        specs.append({"parameter_id": name, "initial": initial, "lower": lower, "upper": upper})
    params = {s["parameter_id"]: s["initial"] for s in specs}
    prediction = _predict(predictor, params, len(y))
    residuals = [prediction[i] - y[i] for i in range(len(y))]
    cost = 0.5 * sum(v * v for v in residuals)
    damping, status, iterations = 1e-3, "MAX_ITERATIONS", 0
    for iteration in range(max_iterations):
        iterations = iteration + 1
        jac = _jacobian(predictor, params, specs, prediction, finite_difference_step)
        npar = len(specs)
        normal = [[sum(row[i] * row[j] for row in jac) for j in range(npar)] for i in range(npar)]
        gradient = [sum(jac[k][i] * residuals[k] for k in range(len(y))) for i in range(npar)]
        if max(abs(v) for v in gradient) <= tolerance:
            status = "CONVERGED"
            break
        damped = [[normal[i][j] + (damping * max(normal[i][i], 1.0) if i == j else 0.0)
                   for j in range(npar)] for i in range(npar)]
        delta = _solve(damped, [-v for v in gradient])
        if delta is None:
            damping *= 10.0
            if damping > 1e12:
                status = "SINGULAR_NORMAL_EQUATIONS"
                break
            continue
        candidate = {
            s["parameter_id"]: min(s["upper"], max(s["lower"], params[s["parameter_id"]] + delta[i]))
            for i, s in enumerate(specs)
        }
        movement = math.sqrt(sum((candidate[k] - params[k]) ** 2 for k in params))
        if movement <= tolerance * (1.0 + math.sqrt(sum(v * v for v in params.values()))):
            status = "CONVERGED"
            break
        candidate_prediction = _predict(predictor, candidate, len(y))
        candidate_residuals = [candidate_prediction[i] - y[i] for i in range(len(y))]
        candidate_cost = 0.5 * sum(v * v for v in candidate_residuals)
        if candidate_cost < cost:
            params, prediction, residuals, cost = candidate, candidate_prediction, candidate_residuals, candidate_cost
            damping = max(damping / 3.0, 1e-12)
        else:
            damping = min(damping * 10.0, 1e13)
            if damping >= 1e13:
                status = "STALLED"
                break
    jac = _jacobian(predictor, params, specs, prediction, finite_difference_step)
    rank = _rank(jac)
    count = len(y)
    return {
        "fit_status": status,
        "iterations": iterations,
        "parameters": params,
        "metrics": {
            "n": count,
            "bias": sum(residuals) / count,
            "mae": sum(abs(v) for v in residuals) / count,
            "rmse": math.sqrt(sum(v * v for v in residuals) / count),
        },
        "identifiability": {
            "local_jacobian_rank": rank,
            "parameter_count": len(specs),
            "locally_full_column_rank": rank == len(specs),
            "interpretation": "LOCAL_SENSITIVITY_RANK_ONLY",
        },
        "active_bounds": [
            s["parameter_id"] for s in specs
            if math.isclose(params[s["parameter_id"]], s["lower"], abs_tol=tolerance)
            or math.isclose(params[s["parameter_id"]], s["upper"], abs_tol=tolerance)
        ],
        "observed": y,
        "predicted": prediction,
        "residuals": residuals,
        "limitations": [
            "Finite-difference local optimizer; non-convex models may converge to local minima.",
            "No confidence intervals, posterior distributions or uncertainty propagation.",
            "Full local Jacobian rank is necessary but not sufficient for practical identifiability.",
            "Caller must define equations, observation mapping, data split and scientifically justified bounds.",
            "Fitting does not automatically assign CALIBRATED or VALIDATED maturity.",
        ],
    }
