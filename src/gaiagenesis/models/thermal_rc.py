"""Single-zone lumped thermal RC screening model.

This model solves a declared first-order energy balance. It is not CFD,
radiation transfer, moisture/evapotranspiration, multi-zone airflow or a
structural/thermal multiphysics solver.
"""
from __future__ import annotations

import math
from typing import Any

from gaiagenesis.core.errors import ModelInputError


def _finite(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ModelInputError(f"{field} must be finite numeric data.")
    return float(value)


def run_thermal_rc(data: dict[str, Any]) -> dict[str, Any]:
    """Integrate C_th dT/dt = UA(T_amb-T) + Q_internal + Q_HVAC."""
    required = {
        "model_id", "initial_temperature_c", "ambient_temperature_c",
        "thermal_capacitance_j_per_k", "envelope_ua_w_per_k",
        "internal_heat_w", "hvac_heat_w", "duration_s", "time_step_s",
    }
    if not isinstance(data, dict) or set(data) != required:
        raise ModelInputError("Thermal RC input must contain exactly: " + ", ".join(sorted(required)) + ".")
    if not isinstance(data["model_id"], str) or not data["model_id"].strip():
        raise ModelInputError("model_id must be non-empty.")
    initial = _finite(data["initial_temperature_c"], "initial_temperature_c")
    ambient = _finite(data["ambient_temperature_c"], "ambient_temperature_c")
    capacity = _finite(data["thermal_capacitance_j_per_k"], "thermal_capacitance_j_per_k")
    ua = _finite(data["envelope_ua_w_per_k"], "envelope_ua_w_per_k")
    internal = _finite(data["internal_heat_w"], "internal_heat_w")
    hvac = _finite(data["hvac_heat_w"], "hvac_heat_w")
    duration = _finite(data["duration_s"], "duration_s")
    step = _finite(data["time_step_s"], "time_step_s")
    if capacity <= 0 or ua < 0 or duration <= 0 or step <= 0:
        raise ModelInputError("Thermal capacitance, duration and timestep must be positive; UA must be non-negative.")
    if step > duration:
        raise ModelInputError("time_step_s cannot exceed duration_s.")
    steps_float = duration / step
    steps = round(steps_float)
    if not math.isclose(steps_float, steps, rel_tol=0.0, abs_tol=1e-10):
        raise ModelInputError("duration_s must be an integer multiple of time_step_s.")
    if ua > 0 and step > capacity / ua:
        raise ModelInputError("Explicit Euler timestep exceeds the linear thermal stability limit C_th/UA.")
    temperature = initial
    envelope_j = 0.0
    internal_j = 0.0
    hvac_j = 0.0
    trajectory = [{"time_s": 0.0, "temperature_c": temperature}]
    for index in range(1, steps + 1):
        envelope_w = ua * (ambient - temperature)
        net_w = envelope_w + internal + hvac
        temperature += net_w * step / capacity
        envelope_j += envelope_w * step
        internal_j += internal * step
        hvac_j += hvac * step
        if not math.isfinite(temperature):
            raise ModelInputError("Thermal integration became non-finite.")
        trajectory.append({"time_s": index * step, "temperature_c": temperature})
    stored_energy_change_j = capacity * (temperature - initial)
    residual_j = stored_energy_change_j - envelope_j - internal_j - hvac_j
    tolerance_j = max(1e-8, abs(stored_energy_change_j) * 1e-10,
                      abs(envelope_j + internal_j + hvac_j) * 1e-10)
    return {
        "model_id": data["model_id"],
        "status": "success",
        "maturity": "IMPLEMENTED",
        "execution_profile": "ARCH_EXPLORE",
        "evidence_status": "NOT_ASSESSED",
        "time_unit": "s",
        "temperature_unit": "degC",
        "trajectory": trajectory,
        "final_temperature_c": temperature,
        "energy_terms_j": {
            "envelope_net_heat": envelope_j,
            "internal_heat": internal_j,
            "hvac_heat": hvac_j,
            "stored_energy_change": stored_energy_change_j,
            "residual": residual_j,
            "tolerance": tolerance_j,
            "energy_balance_passed": abs(residual_j) <= tolerance_j,
        },
        "limitations": [
            "Single well-mixed thermal zone with constant declared parameters and ambient temperature.",
            "No solar/radiative transfer, moisture, evapotranspiration, crop canopy, airflow network, latent heat or thermal bridges.",
            "No geometry/material property inference; UA and thermal capacitance must be supplied with evidence.",
            "No structural, pressure, fluid, control-system or coupled multiphysics solution.",
            "A numerical energy-balance pass is not calibration or validation.",
        ],
    }
