"""First-principles hydrostatic, buoyancy and pipe-loss screening equations."""
from __future__ import annotations

import math
from typing import Any

from gaiagenesis.core.errors import ModelInputError


def _value(config: dict[str, Any], key: str, *, positive: bool = False) -> float:
    value = config[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ModelInputError(f"{key} must be finite numeric data.")
    value = float(value)
    if positive and value <= 0:
        raise ModelInputError(f"{key} must be greater than zero.")
    return value


def run_engineering_screen(config: dict[str, Any]) -> dict[str, Any]:
    """Run one explicitly parameterised screening calculation in SI units."""
    if not isinstance(config, dict) or not isinstance(config.get("operation"), str):
        raise ModelInputError("Engineering screening config requires an operation.")
    operation = config["operation"]
    if operation == "hydrostatic_pressure":
        required = {"operation", "depth_m", "fluid_density_kg_m3", "gravity_m_s2", "atmospheric_pressure_pa"}
        if set(config) != required:
            raise ModelInputError("hydrostatic_pressure config fields are invalid.")
        depth = _value(config, "depth_m")
        density = _value(config, "fluid_density_kg_m3", positive=True)
        gravity = _value(config, "gravity_m_s2", positive=True)
        atmosphere = _value(config, "atmospheric_pressure_pa", positive=True)
        if depth < 0:
            raise ModelInputError("depth_m must be non-negative.")
        gauge = density * gravity * depth
        result = {
            "operation": operation,
            "depth_m": depth,
            "gauge_pressure_pa": gauge,
            "absolute_pressure_pa": atmosphere + gauge,
        }
        limitations = [
            "Static hydrostatic column only; no waves, currents, acceleration, transients or local pressure gradients.",
            "Not a pressure-vessel, collapse, buckling, seal or structural safety calculation.",
        ]
    elif operation == "buoyancy":
        required = {"operation", "displaced_volume_m3", "fluid_density_kg_m3", "system_mass_kg", "gravity_m_s2"}
        if set(config) != required:
            raise ModelInputError("buoyancy config fields are invalid.")
        volume = _value(config, "displaced_volume_m3", positive=True)
        density = _value(config, "fluid_density_kg_m3", positive=True)
        mass = _value(config, "system_mass_kg")
        gravity = _value(config, "gravity_m_s2", positive=True)
        if mass < 0:
            raise ModelInputError("system_mass_kg must be non-negative.")
        buoyant = density * gravity * volume
        weight = mass * gravity
        result = {
            "operation": operation,
            "buoyant_force_n": buoyant,
            "system_weight_n": weight,
            "net_upward_force_n": buoyant - weight,
            "equivalent_mass_margin_kg": density * volume - mass,
        }
        limitations = [
            "Static Archimedean displacement balance only; no tether, anchor, ballast dynamics, waves or stability moments.",
            "Does not establish safe deployment, attachment strength or recoverability.",
        ]
    elif operation == "darcy_weisbach_pipe_loss":
        required = {
            "operation", "pipe_length_m", "inner_diameter_m", "volumetric_flow_m3_s",
            "fluid_density_kg_m3", "darcy_friction_factor", "minor_loss_coefficient",
        }
        if set(config) != required:
            raise ModelInputError("darcy_weisbach_pipe_loss config fields are invalid.")
        length = _value(config, "pipe_length_m", positive=True)
        diameter = _value(config, "inner_diameter_m", positive=True)
        flow = _value(config, "volumetric_flow_m3_s")
        density = _value(config, "fluid_density_kg_m3", positive=True)
        friction = _value(config, "darcy_friction_factor")
        minor = _value(config, "minor_loss_coefficient")
        if flow < 0 or friction < 0 or minor < 0:
            raise ModelInputError("Flow, friction factor and minor-loss coefficient must be non-negative.")
        area = math.pi * diameter**2 / 4.0
        velocity = flow / area
        dynamic_pressure = 0.5 * density * velocity**2
        major_loss = friction * (length / diameter) * dynamic_pressure
        minor_loss = minor * dynamic_pressure
        result = {
            "operation": operation,
            "flow_velocity_m_s": velocity,
            "dynamic_pressure_pa": dynamic_pressure,
            "major_pressure_loss_pa": major_loss,
            "minor_pressure_loss_pa": minor_loss,
            "total_pressure_loss_pa": major_loss + minor_loss,
        }
        limitations = [
            "Steady, incompressible, single-pipe Darcy-Weisbach screening with user-supplied friction and minor-loss coefficients.",
            "No pump curve, network solution, transient water hammer, cavitation, two-phase flow or friction-factor correlation is calculated.",
        ]
    else:
        raise ModelInputError(f"Unsupported engineering screening operation: {operation}")
    return {
        "status": "success",
        "maturity": "IMPLEMENTED",
        "execution_profile": "ARCH_EXPLORE",
        "evidence_status": "NOT_ASSESSED",
        "input": dict(config),
        "result": result,
        "limitations": limitations,
    }
