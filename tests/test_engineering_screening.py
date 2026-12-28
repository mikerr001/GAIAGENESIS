from __future__ import annotations

import math

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.models.engineering_screening import run_engineering_screen


def test_hydrostatic_pressure_returns_gauge_and_absolute_pressure():
    result = run_engineering_screen({
        "operation": "hydrostatic_pressure",
        "depth_m": 10.0,
        "fluid_density_kg_m3": 1000.0,
        "gravity_m_s2": 9.81,
        "atmospheric_pressure_pa": 101325.0,
    })
    assert result["result"]["gauge_pressure_pa"] == pytest.approx(98100.0)
    assert result["result"]["absolute_pressure_pa"] == pytest.approx(199425.0)
    assert result["evidence_status"] == "NOT_ASSESSED"


def test_buoyancy_screen_reports_net_force_and_mass_margin():
    result = run_engineering_screen({
        "operation": "buoyancy",
        "displaced_volume_m3": 0.5,
        "fluid_density_kg_m3": 1000.0,
        "system_mass_kg": 400.0,
        "gravity_m_s2": 9.81,
    })
    assert result["result"]["net_upward_force_n"] == pytest.approx(981.0)
    assert result["result"]["equivalent_mass_margin_kg"] == pytest.approx(100.0)


def test_darcy_weisbach_pipe_loss_accounts_major_and_minor_losses():
    result = run_engineering_screen({
        "operation": "darcy_weisbach_pipe_loss",
        "pipe_length_m": 10.0,
        "inner_diameter_m": 0.1,
        "volumetric_flow_m3_s": 0.001,
        "fluid_density_kg_m3": 1000.0,
        "darcy_friction_factor": 0.02,
        "minor_loss_coefficient": 2.0,
    })
    values = result["result"]
    assert values["total_pressure_loss_pa"] == pytest.approx(
        values["major_pressure_loss_pa"] + values["minor_pressure_loss_pa"]
    )
    assert values["flow_velocity_m_s"] > 0


@pytest.mark.parametrize("config", [
    {"operation": "hydrostatic_pressure", "depth_m": -1, "fluid_density_kg_m3": 1000, "gravity_m_s2": 9.81, "atmospheric_pressure_pa": 101325},
    {"operation": "buoyancy", "displaced_volume_m3": 0, "fluid_density_kg_m3": 1000, "system_mass_kg": 10, "gravity_m_s2": 9.81},
    {"operation": "darcy_weisbach_pipe_loss", "pipe_length_m": 1, "inner_diameter_m": 0.1, "volumetric_flow_m3_s": 0.1, "fluid_density_kg_m3": 1000, "darcy_friction_factor": -1, "minor_loss_coefficient": 0},
])
def test_engineering_screening_rejects_invalid_domain_inputs(config):
    with pytest.raises(ModelInputError):
        run_engineering_screen(config)


def test_engineering_screening_rejects_unknown_operation():
    with pytest.raises(ModelInputError, match="Unsupported"):
        run_engineering_screen({"operation": "structural_fea"})


def test_engineering_screening_registered_adapter_runs_end_to_end():
    from pathlib import Path
    from gaiagenesis.orchestrator.model_runner import run_registered_model

    request = {
        "contract_version": "1.0.0",
        "run_id": "buoyancy-screen-test",
        "params": {"config": {
            "operation": "buoyancy",
            "displaced_volume_m3": 1.0,
            "fluid_density_kg_m3": 1025.0,
            "system_mass_kg": 800.0,
            "gravity_m_s2": 9.81,
        }},
    }
    response = run_registered_model(
        "GAIAGENESIS_ENGINEERING_SCREENING_V1",
        request,
        repository_root=Path(__file__).resolve().parents[1],
    )
    assert response["status"] == "success"
    assert response["result"]["result"]["net_upward_force_n"] == pytest.approx(2207.25)
