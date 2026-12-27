import json
import subprocess

import pytest

from gaiagenesis.adapters.process import AdapterExecutionError, ProcessAdapter


def test_process_adapter_uses_json_contract_and_validates_result(monkeypatch):
    expected = {
        "contract_version": "1.0.0", "run_id": "r1", "status": "success",
        "result": {"x": 1}, "diagnostics": [],
        "provenance": {
            "adapter_id": "fake", "adapter_version": "0.1.0",
            "upstream_status": "admitted",
        },
    }
    def fake_run(command, **kwargs):
        assert command == ["fake-runner", "--json"]
        assert kwargs["shell"] is False
        assert json.loads(kwargs["input"])["run_id"] == "r1"
        return subprocess.CompletedProcess(command, 0, json.dumps(expected), "")
    monkeypatch.setattr(subprocess, "run", fake_run)
    adapter = ProcessAdapter("fake", "0.1.0", ("fake-runner", "--json"))
    assert adapter.run({"contract_version": "1.0.0", "run_id": "r1", "params": {}}) == expected


def test_process_adapter_rejects_nonzero_exit(monkeypatch):
    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, 3, "", "model failed")
    monkeypatch.setattr(subprocess, "run", fake_run)
    adapter = ProcessAdapter("fake", "0.1.0", ("fake-runner",))
    with pytest.raises(AdapterExecutionError, match="exited 3"):
        adapter.run({"contract_version": "1.0.0", "run_id": "r1", "params": {}})


def test_process_adapter_rejects_invalid_json(monkeypatch):
    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, 0, "not-json", "")
    monkeypatch.setattr(subprocess, "run", fake_run)
    adapter = ProcessAdapter("fake", "0.1.0", ("fake-runner",))
    with pytest.raises(AdapterExecutionError, match="valid JSON"):
        adapter.run({"contract_version": "1.0.0", "run_id": "r1", "params": {}})
