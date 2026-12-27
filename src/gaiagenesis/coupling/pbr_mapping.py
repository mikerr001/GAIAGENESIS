"""Explicit conversion from PBR-02 native concentrations to canonical elemental mass pools."""
from __future__ import annotations

import math
from typing import Any

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.state.vector import StateVector, validate_state_vector

# Milligrams per millimole. O2 mass is represented as elemental oxygen mass.
MG_PER_MMOL = {"C": 12.011, "N": 14.007, "P": 30.973761998, "O2": 31.998}


def _positive(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ModelInputError(f"{label} must be finite and greater than zero.")
    return float(value)


def _nonnegative(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ModelInputError(f"{label} must be finite and non-negative.")
    return float(value)


def _mmol_l_to_kg(value: float, volume_l: float, molecular_mass_mg_mmol: float) -> float:
    return value * volume_l * molecular_mass_mg_mmol / 1_000_000.0


def pbr02_row_to_state_vector(
    row: dict[str, Any],
    *,
    state_id: str,
    culture_volume_l: float,
    liquid_density_kg_m3: float,
    quotas_mmol_gdw: dict[str, float],
    evidence_class: str = "SYNTHETIC",
    headspace_oxygen_mmol: float | None = None,
) -> StateVector:
    """Map one PBR row to elemental mass snapshots; this does not infer fluxes."""
    if not isinstance(row, dict):
        raise ModelInputError("PBR row must be an object.")
    required = {"biomass_gDW_L", "dic_mmolC_L", "nitrogen_mmol_L", "phosphorus_mmol_L"}
    missing = required - set(row)
    if missing:
        raise ModelInputError(f"PBR row is missing fields: {sorted(missing)}.")
    oxygen_key = "oxygen_mmol_L" if "oxygen_mmol_L" in row else "dissolved_oxygen_mmol_L"
    if oxygen_key not in row:
        raise ModelInputError(
            "PBR row is missing dissolved oxygen (oxygen_mmol_L or dissolved_oxygen_mmol_L)."
        )
    if not isinstance(state_id, str) or not state_id.strip():
        raise ModelInputError("state_id must be a non-empty string.")
    volume = _positive(culture_volume_l, "culture_volume_l")
    density = _positive(liquid_density_kg_m3, "liquid_density_kg_m3")
    if not isinstance(quotas_mmol_gdw, dict) or set(quotas_mmol_gdw) != {"q_c", "q_n", "q_p"}:
        raise ModelInputError("quotas_mmol_gdw must contain exactly q_c, q_n and q_p.")
    quotas = {key: _positive(value, f"quotas_mmol_gdw.{key}") for key, value in quotas_mmol_gdw.items()}

    biomass = _nonnegative(row["biomass_gDW_L"], "biomass_gDW_L")
    dic = _nonnegative(row["dic_mmolC_L"], "dic_mmolC_L")
    oxygen = _nonnegative(row[oxygen_key], oxygen_key)
    nitrogen = _nonnegative(row["nitrogen_mmol_L"], "nitrogen_mmol_L")
    phosphorus = _nonnegative(row["phosphorus_mmol_L"], "phosphorus_mmol_L")

    pools = [
        {"pool_id": "DIC_C", "resource_id": "C", "quantity": _mmol_l_to_kg(dic, volume, MG_PER_MMOL["C"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "ALGAE_BIOMASS_C", "resource_id": "C", "quantity": _mmol_l_to_kg(biomass * quotas["q_c"], volume, MG_PER_MMOL["C"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "DISSOLVED_N", "resource_id": "N", "quantity": _mmol_l_to_kg(nitrogen, volume, MG_PER_MMOL["N"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "ALGAE_BIOMASS_N", "resource_id": "N", "quantity": _mmol_l_to_kg(biomass * quotas["q_n"], volume, MG_PER_MMOL["N"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "DISSOLVED_P", "resource_id": "P", "quantity": _mmol_l_to_kg(phosphorus, volume, MG_PER_MMOL["P"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "ALGAE_BIOMASS_P", "resource_id": "P", "quantity": _mmol_l_to_kg(biomass * quotas["q_p"], volume, MG_PER_MMOL["P"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "DISSOLVED_O2_O", "resource_id": "O", "quantity": _mmol_l_to_kg(oxygen, volume, MG_PER_MMOL["O2"]), "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "CULTURE_WATER", "resource_id": "H2O", "quantity": volume * density / 1000.0, "unit": "kg", "evidence_class": evidence_class},
    ]
    if headspace_oxygen_mmol is not None:
        headspace = _nonnegative(headspace_oxygen_mmol, "headspace_oxygen_mmol")
        pools.append({
            "pool_id": "HEADSPACE_O2_O",
            "resource_id": "O",
            "quantity": headspace * MG_PER_MMOL["O2"] / 1_000_000.0,
            "unit": "kg",
            "evidence_class": evidence_class,
        })
    return validate_state_vector({"state_id": state_id, "state_version": "1.0.0", "pools": pools})


def habitat_row_to_state_vector(row: dict[str, Any], *, state_id: str,
    liquid_density_kg_m3: float, evidence_class: str = "SYNTHETIC") -> StateVector:
    """Map PBR-06 whole-habitat inventories to canonical elemental mass pools."""
    required = {"oxygen_mmol", "carbon_dioxide_mmol", "water_l", "nitrogen_mmol", "phosphorus_mmol"}
    if not isinstance(row, dict) or not required.issubset(row):
        raise ModelInputError("PBR-06 row is missing required habitat inventory fields.")
    density = _positive(liquid_density_kg_m3, "liquid_density_kg_m3")
    oxygen = _nonnegative(row["oxygen_mmol"], "oxygen_mmol")
    co2 = _nonnegative(row["carbon_dioxide_mmol"], "carbon_dioxide_mmol")
    water = _nonnegative(row["water_l"], "water_l")
    nitrogen = _nonnegative(row["nitrogen_mmol"], "nitrogen_mmol")
    phosphorus = _nonnegative(row["phosphorus_mmol"], "phosphorus_mmol")
    pools = [
        {"pool_id": "HABITAT_CO2_C", "resource_id": "C", "quantity": co2 * MG_PER_MMOL["C"] / 1_000_000.0, "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "HABITAT_O2_O", "resource_id": "O", "quantity": oxygen * MG_PER_MMOL["O2"] / 1_000_000.0, "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "HABITAT_CO2_O", "resource_id": "O", "quantity": co2 * MG_PER_MMOL["O2"] / 1_000_000.0, "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "HABITAT_N", "resource_id": "N", "quantity": nitrogen * MG_PER_MMOL["N"] / 1_000_000.0, "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "HABITAT_P", "resource_id": "P", "quantity": phosphorus * MG_PER_MMOL["P"] / 1_000_000.0, "unit": "kg", "evidence_class": evidence_class},
        {"pool_id": "HABITAT_WATER", "resource_id": "H2O", "quantity": water * density / 1000.0, "unit": "kg", "evidence_class": evidence_class},
    ]
    return validate_state_vector({"state_id": state_id, "state_version": "1.0.0", "pools": pools})
