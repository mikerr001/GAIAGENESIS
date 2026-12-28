from __future__ import annotations

import subprocess

import pytest

from adapters.aquacrop.runner import execute_request


def _request(project_package="aquacrop_projects/demo"):
    return {
        "contract_version": "1.0.0",
        "run_id": "aquacrop-adapter-test",
        "params": {
            "config": {
                "scenario_id": "aquacrop_project_package",
                "project_package": project_package,
                "timeout_seconds": 60,
            }
        },
    }


def _package(workspace):
    package = workspace / "aquacrop_projects" / "demo"
    (package / "LIST").mkdir(parents=True)
    (package / "DATA").mkdir()
    (package / "OUTP").mkdir()
    (package / "LIST" / "ListProjects.txt").write_text("Demo.PRM\n", encoding="utf-8")
    (package / "LIST" / "Demo.PRM").write_text("Demo project\n./DATA/\n", encoding="utf-8")
    (package / "DATA" / "input.dat").write_text("fixture\n", encoding="utf-8")
    return package


def test_aquacrop_adapter_runs_workspace_project_and_hashes_native_outputs(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    package = _package(workspace)
    executable = tmp_path / "aquacrop"
    executable.write_text("test executable marker", encoding="utf-8")
    executable.chmod(0o755)
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(workspace))
    monkeypatch.setenv("GAIAGENESIS_AQUACROP_EXECUTABLE", str(executable))

    def fake_runner(exe, cwd, timeout):
        assert exe == executable
        assert cwd == package
        assert timeout == 60
        (package / "OUTP" / "Daily.OUT").write_text("generated at runtime\n1,2,3\n", encoding="utf-8")
        return subprocess.CompletedProcess([str(exe)], 0, "done", "")

    result = execute_request(_request(), process_runner=fake_runner)
    assert result["status"] == "success"
    assert result["result"]["engine"] == "AquaCrop"
    assert result["result"]["native_output_count"] == 1
    assert result["result"]["canonical_resource_mapping"] == "DISABLED_PENDING_NATIVE_OUTPUT_PARSER_AND_UNIT_AUDIT"
    assert result["provenance"]["source_revision"] == "0e653273fff32fdba01c4555a5f6e21adc707094"
    assert result["result"]["native_output_files"][0]["path"] == "OUTP/Daily.OUT"


def test_aquacrop_adapter_rejects_workspace_path_traversal():
    with pytest.raises(ValueError, match="without traversal"):
        execute_request(_request("../outside"), process_runner=lambda *args: None)


def test_aquacrop_adapter_fails_closed_when_executable_is_missing(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    _package(workspace)
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(workspace))
    monkeypatch.setenv("GAIAGENESIS_AQUACROP_EXECUTABLE", str(tmp_path / "missing-aquacrop"))
    with pytest.raises(RuntimeError, match="executable is not available"):
        execute_request(_request(), process_runner=lambda *args: None)


def test_aquacrop_adapter_rejects_project_file_path_traversal(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    package = _package(workspace)
    (package / "LIST" / "Demo.PRM").write_text("../outside.dat\\n", encoding="utf-8")
    executable = tmp_path / "aquacrop"
    executable.write_text("test executable marker", encoding="utf-8")
    executable.chmod(0o755)
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(workspace))
    monkeypatch.setenv("GAIAGENESIS_AQUACROP_EXECUTABLE", str(executable))
    with pytest.raises(ValueError, match="absolute or parent-traversal"):
        execute_request(_request(), process_runner=lambda *args: None)
