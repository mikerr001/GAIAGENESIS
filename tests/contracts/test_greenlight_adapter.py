from __future__ import annotations

import pytest

from adapters.greenlight.runner import _read_output, execute_request


def _request(weather_file=None, days=2):
    return {
        "contract_version": "1.0.0",
        "run_id": "greenlight-contract-test",
        "params": {
            "config": {
                "scenario_id": "greenlight_tomato_exploratory",
                "model_profile": "katzin_2021_greenhouse_tomato",
                "weather_file": weather_file,
                "simulation_days": days,
                "timeout_seconds": 60,
            }
        },
    }


def _native_result():
    return {
        "row_count": 2,
        "columns": [
            {"name": "Time", "description": "Simulation time", "native_unit": "s"},
            {"name": "tAir", "description": "Greenhouse air temperature", "native_unit": "°C"},
        ],
        "time_start": 0.0,
        "time_end": 86400.0,
        "output_sha256": "a" * 64,
        "output_size_bytes": 128,
        "output_relative_path": "greenlight_runs/greenlight-contract-test/simulation.csv",
    }


def test_greenlight_adapter_preserves_native_metadata_and_disables_resource_mapping(tmp_path, monkeypatch):
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(tmp_path / "workspace"))
    result = execute_request(_request(), simulation_runner=lambda config: _native_result())
    assert result["status"] == "success"
    assert result["result"]["engine"] == "GreenLight"
    assert result["result"]["native_output"]["columns"][1]["native_unit"] == "°C"
    assert result["result"]["canonical_resource_mapping"] == "DISABLED_PENDING_EQUATION_UNIT_AND_AREA_BASIS_AUDIT"
    assert result["provenance"]["source_revision"] == "d6282a1e60734a21502993366816c0acb4397e48"
    assert result["provenance"]["weather_input_mode"] == "MODEL_DEFAULT_CONSTANT_WEATHER"
    assert result["provenance"]["execution_profile"] == "ARCH_EXPLORE"
    assert result["provenance"]["upstream_status"] == "admitted_optional_candidate"


def test_greenlight_adapter_hashes_workspace_weather_and_rejects_outside_paths(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "weather.csv").write_text("synthetic fixture\n", encoding="utf-8")
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(workspace))
    result = execute_request(_request("weather.csv"), simulation_runner=lambda config: _native_result())
    assert result["provenance"]["input_weather_sha256"]
    assert result["provenance"]["weather_input_mode"] == "EXTERNAL_WORKSPACE_CSV"
    with pytest.raises(ValueError, match="clean workspace-relative"):
        execute_request(_request("../outside.csv"), simulation_runner=lambda config: _native_result())


def test_greenlight_adapter_rejects_symlink_weather(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    outside = tmp_path / "outside.csv"
    outside.write_text("not trusted\n", encoding="utf-8")
    (workspace / "weather.csv").symlink_to(outside)
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(workspace))
    with pytest.raises(ValueError, match="Symlinks are not permitted"):
        execute_request(_request("weather.csv"), simulation_runner=lambda config: _native_result())


def test_greenlight_adapter_rejects_unsupported_profile_and_invalid_duration(tmp_path, monkeypatch):
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(tmp_path / "workspace"))
    bad_profile = _request()
    bad_profile["params"]["config"]["model_profile"] = "generic_lettuce"
    with pytest.raises(ValueError, match="model_profile"):
        execute_request(bad_profile, simulation_runner=lambda config: _native_result())
    with pytest.raises(ValueError, match="simulation_days"):
        execute_request(_request(days=0), simulation_runner=lambda config: _native_result())


def test_greenlight_adapter_rejects_nonfinite_or_nonmonotonic_native_results(tmp_path, monkeypatch):
    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(tmp_path / "workspace"))
    bad = _native_result()
    bad["time_end"] = float("nan")
    with pytest.raises(ValueError, match="time range must be finite"):
        execute_request(_request(), simulation_runner=lambda config: bad)
    bad = _native_result()
    bad["time_end"] = 0.0
    with pytest.raises(ValueError, match="strictly increasing"):
        execute_request(_request(), simulation_runner=lambda config: bad)


def test_greenlight_output_parser_checks_metadata_and_finite_monotonic_time(tmp_path):
    output = tmp_path / "output.csv"
    output.write_text(
        "Time,tAir\nSimulation time,Greenhouse air temperature\ns,°C\n0,20\n300,21\n",
        encoding="utf-8",
    )
    parsed = _read_output(output)
    assert parsed["row_count"] == 2
    assert parsed["time_end"] == 300.0
    assert parsed["columns"][1]["native_unit"] == "°C"

    output.write_text(
        "Time,tAir\nSimulation time,Temperature\ns,°C\n0,20\n300,nan\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="non-finite"):
        _read_output(output)


def test_greenlight_worker_keeps_stdout_json_only(tmp_path, monkeypatch, capsys):
    import io
    import json
    import sys
    from adapters.greenlight import runner

    monkeypatch.setenv("GAIAGENESIS_WORKSPACE", str(tmp_path / "workspace"))

    def noisy_model(config):
        print("GreenLight library diagnostic")
        return _native_result()

    monkeypatch.setattr(runner, "_run_model", noisy_model)
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(_request())))
    assert runner.main() == 0
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert payload["status"] == "success"
    assert "GreenLight library diagnostic" in captured.err
