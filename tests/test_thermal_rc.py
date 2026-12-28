from __future__ import annotations

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.models.thermal_rc import run_thermal_rc


def _input(**updates):
    data = {
        "model_id": "thermal-test",
        "initial_temperature_c": 20.0,
        "ambient_temperature_c": 30.0,
        "thermal_capacitance_j_per_k": 10000.0,
        "envelope_ua_w_per_k": 10.0,
        "internal_heat_w": 0.0,
        "hvac_heat_w": 0.0,
        "duration_s": 100.0,
        "time_step_s": 10.0,
    }
    data.update(updates)
    return data


def test_thermal_rc_warms_towards_ambient_and_closes_energy_balance():
    result = run_thermal_rc(_input())
    assert result["status"] == "success"
    assert 20.0 < result["final_temperature_c"] < 30.0
    assert result["energy_terms_j"]["energy_balance_passed"] is True
    assert len(result["trajectory"]) == 11
    assert result["evidence_status"] == "NOT_ASSESSED"


def test_thermal_rc_accounts_internal_and_hvac_heat_with_sign():
    result = run_thermal_rc(_input(internal_heat_w=20.0, hvac_heat_w=-5.0))
    terms = result["energy_terms_j"]
    assert terms["internal_heat"] == pytest.approx(2000.0)
    assert terms["hvac_heat"] == pytest.approx(-500.0)
    assert terms["energy_balance_passed"] is True


def test_thermal_rc_zero_envelope_ua_has_no_ambient_exchange():
    result = run_thermal_rc(_input(envelope_ua_w_per_k=0.0))
    assert result["final_temperature_c"] == pytest.approx(20.0)
    assert result["energy_terms_j"]["envelope_net_heat"] == pytest.approx(0.0)


@pytest.mark.parametrize("updates", [
    {"thermal_capacitance_j_per_k": 0},
    {"envelope_ua_w_per_k": -1},
    {"duration_s": 0},
    {"time_step_s": 0},
    {"thermal_capacitance_j_per_k": 100.0, "time_step_s": 20},
    {"duration_s": 101},
])
def test_thermal_rc_rejects_invalid_or_unstable_configuration(updates):
    with pytest.raises(ModelInputError):
        run_thermal_rc(_input(**updates))


def test_thermal_rc_rejects_non_finite_inputs():
    with pytest.raises(ModelInputError, match="finite"):
        run_thermal_rc(_input(ambient_temperature_c=float("nan")))


def test_thermal_rc_registry_adapter_executes_json_contract():
    from adapters.thermal_rc.runner import execute_request

    request = {
        "contract_version": "1.0.0",
        "run_id": "thermal-adapter-test",
        "params": {"config": _input()},
    }
    result = execute_request(request)
    assert result["status"] == "success"
    assert result["run_id"] == request["run_id"]
    assert result["result"]["energy_terms_j"]["energy_balance_passed"]
    assert result["provenance"]["execution_profile"] == "ARCH_EXPLORE"


def test_thermal_rc_runs_through_registered_project_model_runner(tmp_path):
    from pathlib import Path
    from gaiagenesis.orchestrator.model_runner import run_registered_model

    request = {
        "contract_version": "1.0.0",
        "run_id": "thermal-project-study-test",
        "params": {"config": _input()},
    }
    result = run_registered_model(
        "GAIAGENESIS_THERMAL_RC_V1",
        request,
        repository_root=Path(__file__).resolve().parents[1],
    )
    assert result["status"] == "success"
    assert result["result"]["energy_terms_j"]["energy_balance_passed"] is True
