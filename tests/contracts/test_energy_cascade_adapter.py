from __future__ import annotations

import pytest

from adapters.energy_cascade.runner import execute_request


class Frame:
    def __init__(self, rows):
        self.rows = rows

    def to_dict(self, orient):
        assert orient == "records"
        return self.rows


def request(forcing=None):
    rows = forcing or [
        {"t": 14, "TEMP": 21, "RH": 65, "PPFD": 350, "CO2": 420, "H": 12, "P_ATM": 101.3},
        {"t": 15, "TEMP": 22, "RH": 65, "PPFD": 350, "CO2": 420, "H": 12, "P_ATM": 101.3},
    ]
    return {
        "contract_version": "1.0.0",
        "run_id": "energy-cascade-contract-test",
        "params": {
            "config": {
                "scenario_id": "cea_lettuce_ami_exploratory",
                "forcing": rows,
                "initial_total_crop_biomass_native": 0.0,
                "canopy_closure_diagnostic_days": 22.0,
            }
        },
    }


def test_energy_cascade_adapter_preserves_native_outputs_without_resource_mapping():
    frame = Frame([
        {"DAS": 14, "DOP": 1.2, "DTR": 0.3, "CGR": 0.8, "TEB": 0.8},
        {"DAS": 15, "DOP": 1.3, "DTR": 0.4, "CGR": 0.9, "TEB": 1.7},
    ])
    result = execute_request(request(), simulation_runner=lambda config: frame)
    assert result["status"] == "success"
    assert result["result"]["row_count"] == 2
    assert result["result"]["canonical_resource_mapping"] == "DISABLED_PENDING_EQUATION_AND_UNIT_AUDIT"
    assert result["provenance"]["execution_profile"] == "ARCH_EXPLORE"
    assert any(item["code"] == "NATIVE_UNITS_UNVERIFIED" for item in result["diagnostics"])


def test_energy_cascade_adapter_rejects_nonconsecutive_daily_input():
    forcing = [
        {"t": 14, "TEMP": 21, "RH": 65, "PPFD": 350, "CO2": 420, "H": 12, "P_ATM": 101.3},
        {"t": 16, "TEMP": 22, "RH": 65, "PPFD": 350, "CO2": 420, "H": 12, "P_ATM": 101.3},
    ]
    with pytest.raises(ValueError, match="consecutive integer days"):
        execute_request(request(forcing), simulation_runner=lambda config: Frame([]))


def test_energy_cascade_adapter_rejects_out_of_range_environmental_input():
    forcing = [
        {"t": 14, "TEMP": 21, "RH": 65, "PPFD": 350, "CO2": 420, "H": 12, "P_ATM": 101.3},
        {"t": 15, "TEMP": 22, "RH": 120, "PPFD": 350, "CO2": 420, "H": 12, "P_ATM": 101.3},
    ]
    with pytest.raises(ValueError, match="RH must be between"):
        execute_request(request(forcing), simulation_runner=lambda config: Frame([]))
