from __future__ import annotations

import json

import pytest

from gaiagenesis.projects.factory import new_project
from gaiagenesis.projects.studies import canonical_hash, execute_design_study, preflight


def _model_selection(model_id="PBR-03"):
    return [{"model_id": model_id, "params": {"duration_hours": 24}, "context": {"scenario": "test"}}]


def _successful_result(request):
    return {
        "contract_version": "1.0.0",
        "run_id": request["run_id"],
        "status": "success",
        "result": {"trajectory": [{"time_h": 0, "phase": 0.1}]},
        "diagnostics": [],
        "provenance": {
            "adapter_id": "PBR-03",
            "adapter_version": "0.1.0",
            "upstream_status": "admitted",
        },
    }


def test_preflight_accepts_registered_executable_model():
    project = new_project("Model study", "model-study", "underwater", "Test model workflow")
    result = preflight(project, selected_models=_model_selection())
    assert result["ready"] is True
    assert result["selected_model_ids"] == ["PBR-03"]


def test_preflight_rejects_unknown_duplicate_and_non_executable_models():
    project = new_project("Model study", "model-study", "blank")
    assert not preflight(project, selected_models=_model_selection("NO_SUCH_MODEL"))["ready"]
    assert not preflight(project, selected_models=_model_selection("GENERIC_INVENTORY_BALANCE_V1"))["ready"]
    duplicated = _model_selection() * 2
    assert not preflight(project, selected_models=duplicated)["ready"]


def test_project_study_executes_registered_model_and_persists_reproducible_receipt(tmp_path, monkeypatch):
    project = new_project("Model study", "model-study", "underwater", "Test model workflow")
    seen = []

    def fake_runner(model_id, request, **kwargs):
        seen.append((model_id, request, kwargs))
        return _successful_result(request)

    monkeypatch.setattr("gaiagenesis.projects.studies.run_registered_model", fake_runner)
    selected = _model_selection()
    outcome = execute_design_study(project, tmp_path, selected_models=selected)
    receipt = outcome["receipt"]

    assert receipt["execution_status"] == "success"
    assert len(receipt["model_runs"]) == 1
    model_run = receipt["model_runs"][0]
    assert model_run["status"] == "success"
    assert model_run["request_sha256"] == canonical_hash(model_run["request"])
    assert model_run["result_sha256"] == canonical_hash(model_run["result"])
    assert model_run["source_revision"]
    assert model_run["evidence_status"] == "NOT_ASSESSED"
    assert seen[0][0] == "PBR-03"
    assert seen[0][1]["params"] == {"duration_hours": 24}
    persisted = json.loads(open(outcome["path"], encoding="utf-8").read())
    assert persisted["receipt_sha256"] == receipt["receipt_sha256"]
    assert persisted["model_runs"][0]["request_sha256"] == model_run["request_sha256"]


def test_model_failure_is_recorded_without_fabricating_success(tmp_path, monkeypatch):
    project = new_project("Model study", "model-study", "blank")

    def failing_runner(*args, **kwargs):
        raise RuntimeError("upstream process failed")

    monkeypatch.setattr("gaiagenesis.projects.studies.run_registered_model", failing_runner)
    outcome = execute_design_study(project, tmp_path, selected_models=_model_selection())
    run = outcome["receipt"]["model_runs"][0]
    assert outcome["receipt"]["execution_status"] == "partial_or_failed"
    assert run["status"] == "failed"
    assert "upstream process failed" in run["error"]
    assert "result" not in run


def test_model_timeout_is_bounded_in_preflight():
    project = new_project("Model study", "model-study", "blank")
    selected = [{"model_id": "PBR-03", "params": {}, "timeout_seconds": 601}]
    result = preflight(project, selected_models=selected)
    assert not result["ready"]
    assert any("timeout_seconds" in item for item in result["blockers"])
