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


def test_process_adapter_honors_smaller_request_timeout(monkeypatch):
    expected = {
        "contract_version": "1.0.0", "run_id": "r-timeout", "status": "success",
        "result": {}, "diagnostics": [],
        "provenance": {"adapter_id": "fake", "adapter_version": "0.1.0", "upstream_status": "admitted"},
    }

    def fake_run(command, **kwargs):
        assert kwargs["timeout"] == 7.5
        return subprocess.CompletedProcess(command, 0, json.dumps(expected), "")

    monkeypatch.setattr(subprocess, "run", fake_run)
    adapter = ProcessAdapter("fake", "0.1.0", ("fake-runner",), timeout_seconds=30)
    request = {
        "contract_version": "1.0.0", "run_id": "r-timeout",
        "params": {"config": {"timeout_seconds": 7.5}},
    }
    assert adapter.run(request) == expected


def test_process_adapter_rejects_invalid_request_timeout_before_spawn(monkeypatch):
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: pytest.fail("must not spawn"))
    adapter = ProcessAdapter("fake", "0.1.0", ("fake-runner",), timeout_seconds=30)
    request = {
        "contract_version": "1.0.0", "run_id": "r-timeout",
        "params": {"config": {"timeout_seconds": float("nan")}},
    }
    with pytest.raises(AdapterExecutionError, match="finite positive"):
        adapter.run(request)


@pytest.mark.parametrize("timeout", [0, -1, float("nan"), float("inf")])
def test_process_adapter_rejects_invalid_global_timeout(timeout):
    with pytest.raises(ValueError, match="finite and positive"):
        ProcessAdapter("fake", "0.1.0", ("fake-runner",), timeout_seconds=timeout)
