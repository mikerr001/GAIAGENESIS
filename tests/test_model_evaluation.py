from __future__ import annotations

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.verification.model_evaluation import (
    evaluate_prediction_evidence,
    evaluate_validation_gate,
)


def _registry():
    return {
        "registry_version": "1.0",
        "records": [{
            "source_id": "DATASET-001",
            "title": "Synthetic measured reference dataset",
            "creator": "Test laboratory",
            "publisher": "Test laboratory",
            "source_type": "DATASET",
            "publication_date": None,
            "retrieved_date": None,
            "url": None,
            "license_status": "OPEN",
            "applicability_domain": "test-only",
            "limitations": ["Synthetic test fixture; not real biological evidence."],
            "notes": [],
        }],
    }


def _evidence(role="VALIDATION", dataset_id="holdout-2026"):
    return {
        "model_id": "PBR-02",
        "model_revision": "test-revision",
        "dataset_id": dataset_id,
        "dataset_role": role,
        "source_id": "DATASET-001",
        "calibration_dataset_ids": ["calibration-2025"] if role == "VALIDATION" else [],
        "variables": [{
            "variable_id": "biomass_gDW_L",
            "unit": "g/L",
            "observations": [
                {"observation_id": "o1", "time": 0, "observed": 1.0, "predicted": 1.1},
                {"observation_id": "o2", "time": 1, "observed": 2.0, "predicted": 1.9},
                {"observation_id": "o3", "time": 2, "observed": 3.0, "predicted": 3.1},
            ],
        }],
    }


def test_independent_validation_metrics_are_computed_with_dataset_provenance():
    result = evaluate_prediction_evidence(_evidence(), _registry())
    metric = result["metrics"][0]
    assert result["assessment_status"] == "INDEPENDENT_VALIDATION_DIAGNOSTICS_ONLY"
    assert metric["n"] == 3
    assert metric["mae"] == pytest.approx(0.1)
    assert metric["rmse"] == pytest.approx((0.03 / 3) ** 0.5)
    assert result["evidence_status"] == "NOT_ASSESSED"


def test_calibration_dataset_cannot_be_reused_as_validation_dataset():
    with pytest.raises(ModelInputError, match="must be independent"):
        evaluate_prediction_evidence(_evidence(dataset_id="calibration-2025"), _registry())


def test_validation_requires_separate_calibration_dataset_ids():
    data = _evidence()
    data["calibration_dataset_ids"] = []
    with pytest.raises(ModelInputError, match="at least one calibration"):
        evaluate_prediction_evidence(data, _registry())


def test_prediction_evidence_requires_registered_dataset_source():
    data = _evidence()
    data["source_id"] = "MISSING"
    with pytest.raises(ModelInputError, match="Unknown evidence source"):
        evaluate_prediction_evidence(data, _registry())


def test_duplicate_observation_ids_and_non_finite_predictions_are_rejected():
    data = _evidence()
    data["variables"][0]["observations"][1]["observation_id"] = "o1"
    with pytest.raises(ModelInputError, match="unique"):
        evaluate_prediction_evidence(data, _registry())
    data = _evidence()
    data["variables"][0]["observations"][0]["predicted"] = float("nan")
    with pytest.raises(ModelInputError, match="finite"):
        evaluate_prediction_evidence(data, _registry())


def test_validation_gate_requires_explicit_criteria_and_does_not_assign_maturity():
    evaluation = evaluate_prediction_evidence(_evidence(), _registry())
    criteria = {"biomass_gDW_L": {"minimum_n": 3, "maximum_mae": 0.2, "maximum_rmse": 0.2}}
    pending = evaluate_validation_gate(evaluation, criteria, "PENDING")
    assert pending["status"] == "VALIDATION_CRITERIA_MET_PENDING_REVIEW"
    approved = evaluate_validation_gate(evaluation, criteria, "APPROVED")
    assert approved["status"] == "VALIDATION_CRITERIA_MET_REVIEWER_APPROVED_PENDING_RELEASE_AUTHORITY"
    assert approved["maturity_change"] == "NONE"


def test_validation_gate_rejects_failed_thresholds_and_calibration_only_results():
    evaluation = evaluate_prediction_evidence(_evidence(), _registry())
    failed = evaluate_validation_gate(
        evaluation,
        {"biomass_gDW_L": {"minimum_n": 3, "maximum_mae": 0.01, "maximum_rmse": 0.01}},
        "APPROVED",
    )
    assert failed["status"] == "VALIDATION_CRITERIA_FAILED"
    calibration = evaluate_prediction_evidence(_evidence("CALIBRATION", "calibration-2025"), _registry())
    with pytest.raises(ModelInputError, match="independent VALIDATION"):
        evaluate_validation_gate(calibration, {"biomass_gDW_L": {"minimum_n": 3, "maximum_mae": 1, "maximum_rmse": 1}}, "APPROVED")


def test_evaluate_cli_writes_evidence_metrics_without_assigning_validated_status(tmp_path, capsys):
    import json
    from gaiagenesis.cli.main import main

    evidence_path = tmp_path / "evidence.json"
    registry_path = tmp_path / "sources.json"
    output_path = tmp_path / "evaluation.json"
    evidence_path.write_text(json.dumps(_evidence()), encoding="utf-8")
    registry_path.write_text(json.dumps(_registry()), encoding="utf-8")
    assert main(["evaluate", str(evidence_path), "--source-registry", str(registry_path), "--output", str(output_path)]) == 0
    result = json.loads(output_path.read_text(encoding="utf-8"))
    assert result["evaluation"]["evidence_status"] == "NOT_ASSESSED"
    assert "VALIDATED" not in result["evaluation"]
    assert "EVIDENCE METRICS" in capsys.readouterr().out


def test_observation_times_must_be_strictly_increasing():
    data = _evidence()
    data["variables"][0]["observations"][2]["time"] = 0.5
    with pytest.raises(ModelInputError, match="strictly increasing"):
        evaluate_prediction_evidence(data, _registry())
