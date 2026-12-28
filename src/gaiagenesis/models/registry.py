"""Explicit, evidence-aware registry of model execution capabilities.

Registry metadata describes executable scope; it is not a scientific endorsement.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ModelDescriptor:
    model_id: str
    display_name: str
    engine: str
    scenario_domains: tuple[str, ...]
    crop_or_subject: tuple[str, ...]
    capabilities: tuple[str, ...]
    native_time_basis: str
    execution_status: str
    maturity: str
    canonical_mapping: str
    source_repository: str | None
    source_revision: str | None
    source_license: str | None
    adapter_path: str | None
    optional_runtime: str | None
    limitations: tuple[str, ...]


_MODELS = (
    ModelDescriptor(
        model_id="GENERIC_INVENTORY_BALANCE_V1",
        display_name="Generic inventory balance",
        engine="GAIAGENESIS analytical core",
        scenario_domains=("generic", "underwater", "kenya_asal", "mars_reference"),
        crop_or_subject=("resource pools",),
        capabilities=("inventory_balance", "external_flux_accounting", "conservation_audit"),
        native_time_basis="user-supplied fixed interval",
        execution_status="implemented",
        maturity="TESTED",
        canonical_mapping="native canonical pool accounting",
        source_repository=None,
        source_revision=None,
        source_license=None,
        adapter_path=None,
        optional_runtime=None,
        limitations=("No biological kinetics, growth, transport, heat or fluid dynamics.",),
    ),
    ModelDescriptor(
        model_id="FAO_AQUACROP_V7_3",
        display_name="FAO AquaCrop v7.3",
        engine="Fortran",
        scenario_domains=("kenya_asal_field",),
        crop_or_subject=("herbaceous field crops",),
        capabilities=("soil_water_balance", "crop_yield_response", "soil_fertility", "salinity"),
        native_time_basis="daily",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        canonical_mapping="disabled; native output files are hashed only",
        source_repository="https://github.com/KUL-RSDA/AquaCrop",
        source_revision="0e653273fff32fdba01c4555a5f6e21adc707094",
        source_license="BSD-3-Clause",
        adapter_path="adapters/aquacrop/runner.py",
        optional_runtime="GNU Fortran compiler and pinned executable",
        limitations=("Field soil-crop model; not hydroponic, underwater or algae physiology.", "Kenya calibration and validation not assessed."),
    ),
    ModelDescriptor(
        model_id="ENERGY_CASCADE_AMI_LETTUCE",
        display_name="Energy Cascade AMI lettuce",
        engine="Python",
        scenario_domains=("controlled_environment", "underwater_greenhouse_candidate"),
        crop_or_subject=("lettuce",),
        capabilities=("daily_crop_growth_exploration", "photosynthesis_proxy", "transpiration_proxy"),
        native_time_basis="daily",
        execution_status="adapter_implemented",
        maturity="ARCH_EXPLORE",
        canonical_mapping="disabled pending native equation and unit audit",
        source_repository="https://github.com/donaldscoon/Energy_Cascade_Models",
        source_revision="c0f5f3e890732ac1416ec8bbb1eb90e444e81e90",
        source_license="MIT",
        adapter_path="adapters/energy_cascade/runner.py",
        optional_runtime="NumPy and pandas",
        limitations=("Exploratory lettuce model; nutrient-solution N/P uptake is not modelled.", "Native output units and physiological assumptions not validated."),
    ),
    ModelDescriptor(
        model_id="KATZIN_2021_GREENHOUSE_TOMATO",
        display_name="GreenLight Katzin 2021 greenhouse / Vanthoor tomato",
        engine="Python ODE framework",
        scenario_domains=("controlled_environment", "underwater_greenhouse_candidate"),
        crop_or_subject=("tomato",),
        capabilities=("greenhouse_climate", "greenhouse_energy", "tomato_crop_growth", "native_output_metadata"),
        native_time_basis="native seconds",
        execution_status="adapter_implemented",
        maturity="ARCH_EXPLORE",
        canonical_mapping="disabled pending equation, unit and area-basis audit",
        source_repository="https://github.com/davkat1/GreenLight",
        source_revision="d6282a1e60734a21502993366816c0acb4397e48",
        source_license="BSD-3-Clause-Clear",
        adapter_path="adapters/greenlight/runner.py",
        optional_runtime="Isolated GreenLight environment; NumPy, numexpr, SciPy, pandas, Matplotlib and tkcalendar",
        limitations=("Tomato parameterisation only; not lettuce or algae.", "No explicit hydroponic nutrient-solution N/P uptake subsystem.", "Constant-weather smoke is not scenario evidence."),
    ),
)


def list_models(*, scenario_domain: str | None = None, capability: str | None = None) -> list[dict]:
    """Return stable model descriptors, optionally filtered by exact domain/capability."""
    records = []
    for model in _MODELS:
        if scenario_domain is not None and scenario_domain not in model.scenario_domains:
            continue
        if capability is not None and capability not in model.capabilities:
            continue
        item = asdict(model)
        for key, value in item.items():
            if isinstance(value, tuple):
                item[key] = list(value)
        records.append(item)
    return records


def get_model(model_id: str) -> dict:
    """Return one descriptor or raise KeyError for an unknown model ID."""
    for item in list_models():
        if item["model_id"] == model_id:
            return item
    raise KeyError(model_id)
