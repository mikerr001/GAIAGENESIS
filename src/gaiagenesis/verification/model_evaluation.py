"""Evidence-linked calibration/validation diagnostics for model predictions.

Metrics are diagnostics, not an automatic declaration of model validity.
Calibration and independent validation datasets must have distinct IDs.
"""
from __future__ import annotations

import math
from typing import Any

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.verification.evidence_registry import validate_source_registry


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ModelInputError(f"{label} must be finite numeric data.")
    return float(value)


def evaluate_prediction_evidence(data: dict[str, Any], source_registry: dict[str, Any] | None = None) -> dict[str, Any]:
    required = {
        "model_id", "model_revision", "dataset_id", "dataset_role",
        "source_id", "calibration_dataset_ids", "variables",
    }
    if not isinstance(data, dict) or set(data) - required - {"source_registry"} or not required.issubset(data):
        raise ModelInputError("Prediction evidence input must contain: " + ", ".join(sorted(required)) + ".")
    for field in ("model_id", "model_revision", "dataset_id", "source_id"):
        if not isinstance(data[field], str) or not data[field].strip():
            raise ModelInputError(f"{field} must be a non-empty string.")
    role = data["dataset_role"]
    if role not in {"CALIBRATION", "VALIDATION"}:
        raise ModelInputError("dataset_role must be CALIBRATION or VALIDATION.")
    calibration_ids = data["calibration_dataset_ids"]
    if not isinstance(calibration_ids, list) or any(not isinstance(x, str) or not x.strip() for x in calibration_ids):
        raise ModelInputError("calibration_dataset_ids must be an array of non-empty dataset IDs.")
    if len(set(calibration_ids)) != len(calibration_ids):
        raise ModelInputError("calibration_dataset_ids must be unique.")
    if role == "CALIBRATION" and calibration_ids:
        raise ModelInputError("Calibration records must not declare prior calibration_dataset_ids.")
    if role == "VALIDATION":
        if not calibration_ids:
            raise ModelInputError("Independent validation requires at least one calibration dataset ID.")
        if data["dataset_id"] in calibration_ids:
            raise ModelInputError("Validation dataset must be independent of every calibration dataset.")
    registry = validate_source_registry(source_registry if source_registry is not None else data.get("source_registry"))
    sources = {record["source_id"]: record for record in registry["records"]}
    source = sources.get(data["source_id"])
    if source is None:
        raise ModelInputError(f"Unknown evidence source_id: {data['source_id']}")
    if source["source_type"] not in {"DATASET", "PROJECT_MEASUREMENT"}:
        raise ModelInputError("Prediction evidence source must be a DATASET or PROJECT_MEASUREMENT.")
    variables = data["variables"]
    if not isinstance(variables, list) or not variables:
        raise ModelInputError("variables must be a non-empty array.")
    seen_variables: set[str] = set()
    metrics = []
    for index, variable in enumerate(variables):
        if not isinstance(variable, dict) or set(variable) != {"variable_id", "unit", "observations"}:
            raise ModelInputError(f"variables[{index}] must contain variable_id, unit and observations.")
        name, unit = variable["variable_id"], variable["unit"]
        if not isinstance(name, str) or not name.strip() or name in seen_variables:
            raise ModelInputError(f"variables[{index}].variable_id must be unique and non-empty.")
        if not isinstance(unit, str) or not unit.strip():
            raise ModelInputError(f"variables[{index}].unit must be non-empty.")
        seen_variables.add(name)
        observations = variable["observations"]
        if not isinstance(observations, list) or not observations:
            raise ModelInputError(f"variables[{index}].observations must be non-empty.")
        ids: set[str] = set()
        residuals = []
        observed_values = []
        previous_time = None
        for obs_index, obs in enumerate(observations):
            if not isinstance(obs, dict) or set(obs) != {"observation_id", "time", "observed", "predicted"}:
                raise ModelInputError(f"variables[{index}].observations[{obs_index}] has invalid fields.")
            oid = obs["observation_id"]
            if not isinstance(oid, str) or not oid.strip() or oid in ids:
                raise ModelInputError("Observation IDs must be unique and non-empty within a variable.")
            ids.add(oid)
            current_time = _number(obs["time"], "observation time")
            if previous_time is not None and current_time <= previous_time:
                raise ModelInputError("Observation times must be strictly increasing within each variable.")
            previous_time = current_time
            observed = _number(obs["observed"], "observed value")
            predicted = _number(obs["predicted"], "predicted value")
            observed_values.append(observed)
            residuals.append(predicted - observed)
        count = len(residuals)
        bias = sum(residuals) / count
        mae = sum(abs(value) for value in residuals) / count
        rmse = math.sqrt(sum(value * value for value in residuals) / count)
        mean_observed = sum(observed_values) / count
        total_variance = sum((value - mean_observed) ** 2 for value in observed_values)
        r_squared = None if count < 2 or total_variance == 0 else 1.0 - sum(value * value for value in residuals) / total_variance
        observed_range = max(observed_values) - min(observed_values)
        nrmse_range = None if observed_range == 0 else rmse / observed_range
        metrics.append({
            "variable_id": name,
            "unit": unit,
            "n": count,
            "bias": bias,
            "mae": mae,
            "rmse": rmse,
            "nrmse_by_observed_range": nrmse_range,
            "r_squared": r_squared,
            "interpretation": "PREDICTION_ERROR_METRICS_ONLY_NOT_A_VALIDITY_DECISION",
        })
    return {
        "model_id": data["model_id"],
        "model_revision": data["model_revision"],
        "dataset_id": data["dataset_id"],
        "dataset_role": role,
        "calibration_dataset_ids": list(calibration_ids),
        "source_id": data["source_id"],
        "source_record": source,
        "metrics": metrics,
        "assessment_status": "CALIBRATION_DIAGNOSTICS_ONLY" if role == "CALIBRATION" else "INDEPENDENT_VALIDATION_DIAGNOSTICS_ONLY",
        "evidence_status": "NOT_ASSESSED",
        "maturity": "IMPLEMENTED",
        "limitations": [
            "Metrics do not establish model validity, causal adequacy or applicability outside the evaluated dataset.",
            "Calibration diagnostics do not fit parameters; parameter estimation and identifiability analysis are separate tasks.",
            "Validation independence is checked by dataset ID only; data leakage through shared sites, specimens, time windows or preprocessing must be reviewed.",
            "Acceptance thresholds, uncertainty coverage, residual structure, sensitivity and domain shift require separate assessment.",
            "No software test or metric result automatically changes model maturity to CALIBRATED or VALIDATED.",
        ],
    }


def evaluate_validation_gate(evaluation: dict[str, Any], criteria: dict[str, Any], reviewer_decision: str) -> dict[str, Any]:
    """Check declared metric thresholds; human sign-off remains a separate requirement."""
    if not isinstance(evaluation, dict) or evaluation.get("dataset_role") != "VALIDATION":
        raise ModelInputError("Validation gate requires an independent VALIDATION evaluation.")
    if not isinstance(criteria, dict) or not criteria:
        raise ModelInputError("criteria must be a non-empty mapping keyed by variable_id.")
    if reviewer_decision not in {"PENDING", "APPROVED", "REJECTED"}:
        raise ModelInputError("reviewer_decision must be PENDING, APPROVED or REJECTED.")
    metric_map = {item["variable_id"]: item for item in evaluation.get("metrics", [])}
    outcomes = []
    for variable_id, limits in criteria.items():
        if variable_id not in metric_map or not isinstance(limits, dict) or set(limits) != {"minimum_n", "maximum_mae", "maximum_rmse"}:
            raise ModelInputError(f"Invalid validation criteria for variable {variable_id!r}.")
        n_min = limits["minimum_n"]
        if isinstance(n_min, bool) or not isinstance(n_min, int) or n_min < 1:
            raise ModelInputError(f"{variable_id}.minimum_n must be a positive integer.")
        max_mae = _number(limits["maximum_mae"], f"{variable_id}.maximum_mae")
        max_rmse = _number(limits["maximum_rmse"], f"{variable_id}.maximum_rmse")
        if max_mae < 0 or max_rmse < 0:
            raise ModelInputError("Validation error limits must be non-negative.")
        metric = metric_map[variable_id]
        passed = metric["n"] >= n_min and metric["mae"] <= max_mae and metric["rmse"] <= max_rmse
        outcomes.append({"variable_id": variable_id, "passed": passed, "n": metric["n"], "mae": metric["mae"], "rmse": metric["rmse"]})
    all_passed = len(outcomes) == len(metric_map) and all(item["passed"] for item in outcomes)
    if not all_passed:
        status = "VALIDATION_CRITERIA_FAILED"
    elif reviewer_decision == "APPROVED":
        status = "VALIDATION_CRITERIA_MET_REVIEWER_APPROVED_PENDING_RELEASE_AUTHORITY"
    elif reviewer_decision == "REJECTED":
        status = "VALIDATION_REJECTED_BY_REVIEWER"
    else:
        status = "VALIDATION_CRITERIA_MET_PENDING_REVIEW"
    return {
        "model_id": evaluation["model_id"],
        "model_revision": evaluation["model_revision"],
        "dataset_id": evaluation["dataset_id"],
        "status": status,
        "criteria": criteria,
        "outcomes": outcomes,
        "reviewer_decision": reviewer_decision,
        "maturity_change": "NONE",
        "interpretation": "A threshold check is not by itself scientific validation or release approval.",
    }
