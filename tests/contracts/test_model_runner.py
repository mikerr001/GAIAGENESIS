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
