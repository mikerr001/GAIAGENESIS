from __future__ import annotations

import pytest

from gaiagenesis.orchestrator import model_runner


def test_registered_model_runner_uses_only_registry_adapter_and_validates_result(tmp_path, monkeypatch):
    adapter_path = tmp_path / "adapters" / "greenlight" / "runner.py"
    adapter_path.parent.mkdir(parents=True)
    adapter_path.write_text("# registered adapter fixture\n", encoding="utf-8")
    calls = {}

    class FakeProcessAdapter:
        def __init__(self, **kwargs):
            calls.update(kwargs)

        def run(self, request):
            calls["request"] = request
            return {"contract_version": "1.0.0", "run_id": request["run_id"], "status": "success"}

    monkeypatch.setattr(model_runner, "get_model", lambda model_id: {
        "model_id": model_id, "adapter_path": "adapters/greenlight/runner.py"
    })
    monkeypatch.setattr(model_runner, "ProcessAdapter", FakeProcessAdapter)
    request = {"contract_version": "1.0.0", "run_id": "registry-run", "params": {}}
    result = model_runner.run_registered_model("GREENLIGHT", request, timeout_seconds=44, repository_root=tmp_path)
    assert result["status"] == "success"
    assert calls["command"][1] == str(adapter_path)
    assert calls["timeout_seconds"] == 44
    assert calls["request"] == request


def test_registered_model_runner_rejects_missing_or_unsafe_adapter(tmp_path, monkeypatch):
    monkeypatch.setattr(model_runner, "get_model", lambda model_id: {
        "model_id": model_id, "adapter_path": "../outside.py"
    })
    with pytest.raises(RuntimeError, match="outside the repository"):
        model_runner.run_registered_model("bad", {"contract_version": "1.0.0", "run_id": "r", "params": {}}, repository_root=tmp_path)

    monkeypatch.setattr(model_runner, "get_model", lambda model_id: {
        "model_id": model_id, "adapter_path": None
    })
    with pytest.raises(ValueError, match="analytical-core-only"):
        model_runner.run_registered_model("core", {"contract_version": "1.0.0", "run_id": "r", "params": {}}, repository_root=tmp_path)


def test_run_model_cli_writes_registered_adapter_receipt(tmp_path, monkeypatch, capsys):
    import json
    from gaiagenesis.cli.main import main

    request_path = tmp_path / "request.json"
    request_path.write_text(json.dumps({
        "contract_version": "1.0.0", "run_id": "cli-run", "params": {}
    }), encoding="utf-8")
    output_path = tmp_path / "result.json"
    monkeypatch.setattr(model_runner, "run_registered_model", lambda model_id, request, timeout_seconds: {
        "contract_version": "1.0.0", "run_id": request["run_id"], "status": "success",
        "result": {}, "diagnostics": [],
        "provenance": {"adapter_id": model_id, "adapter_version": "0.1.0", "upstream_status": "admitted"},
    })
    assert main(["run-model", "fixture", str(request_path), "--output", str(output_path)]) == 0
    assert json.loads(output_path.read_text(encoding="utf-8"))["run_id"] == "cli-run"
    assert "MODEL RUN: cli-run (success)" in capsys.readouterr().out



def test_ccmp1629_series4a_adapter_executes_from_versioned_repository_data():
    import uuid
    from gaiagenesis.orchestrator.model_runner import run_registered_model

    request = {
        "contract_version": "1.0.0",
        "run_id": f"ccmp1629-ci-{uuid.uuid4().hex[:12]}",
        "params": {},
    }
    result = run_registered_model(
        "CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1",
        request,
        timeout_seconds=60,
    )
    assert result["status"] == "success"
    fit = result["result"]["fit"]
    assert fit["fit_status"] == "CONVERGED"
    assert fit["split"]["calibration_n"] == 40
    assert fit["split"]["holdout_n"] == 24
    photo = result["result"]["photophysiology_summary"]
    assert photo["curve_count"] == 256
    assert photo["phase_record_count"] == 1792
    assert photo["negative_values_preserved"] is True
    assert result["provenance"]["model_maturity"] == "TESTED"
    assert result["provenance"]["evidence_status"] == "NOT_ASSESSED"
    assert len(result["provenance"]["raw_dataset_sha256"]) == 6
