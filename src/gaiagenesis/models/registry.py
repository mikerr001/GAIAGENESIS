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
    execution_profile: str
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
        execution_profile="ACCOUNTING_ONLY",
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
        execution_profile="ARCH_EXPLORE",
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
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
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
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="disabled pending equation, unit and area-basis audit",
        source_repository="https://github.com/davkat1/GreenLight",
        source_revision="d6282a1e60734a21502993366816c0acb4397e48",
        source_license="BSD-3-Clause-Clear",
        adapter_path="adapters/greenlight/runner.py",
        optional_runtime="Isolated GreenLight environment; NumPy, numexpr, SciPy, pandas, Matplotlib and tkcalendar",
        limitations=("Tomato parameterisation only; not lettuce or algae.", "No explicit hydroponic nutrient-solution N/P uptake subsystem.", "Constant-weather smoke is not scenario evidence."),
    ),
    ModelDescriptor(
        model_id="PBR-02",
        display_name="PBR-02 reduced well-mixed algal culture",
        engine="GAIAGENESIS PBR-Digital-Biosphere adapter",
        scenario_domains=("underwater_pbr_candidate", "controlled_environment"),
        crop_or_subject=("reduced algal culture",),
        capabilities=("algal_culture_dynamics", "C_N_P_O_state_accounting", "parameterized_ode"),
        native_time_basis="days",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="C/N/P/O state snapshots mapped; no independent biological validation",
        source_repository="https://github.com/mikerr001/PBR-Digital-Biosphere",
        source_revision="465946b5557d85f452b0ee6b60eca6a35c85562d",
        source_license="No LICENSE file at pinned revision; internal source",
        adapter_path="adapters/pbr02/runner.py",
        optional_runtime="NumPy and SciPy",
        limitations=("Reduced well-mixed culture model; not a validated species-general photobioreactor.", "Synthetic fixtures do not establish measured growth rates."),
    ),
    ModelDescriptor(
        model_id="PBR-02/PBR-04",
        display_name="PBR-02/PBR-04 coupled flat-panel reactor",
        engine="GAIAGENESIS PBR-Digital-Biosphere adapter",
        scenario_domains=("underwater_pbr_candidate", "controlled_environment"),
        crop_or_subject=("flat-panel algal photobioreactor",),
        capabilities=("algal_culture_dynamics", "flat_panel_geometry", "oxygen_gas_transfer", "lumped_thermal_balance"),
        native_time_basis="days",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="C/N/P/O/H2O state snapshots; carbon gas transfer disabled pending carbonate speciation",
        source_repository="https://github.com/mikerr001/PBR-Digital-Biosphere",
        source_revision="465946b5557d85f452b0ee6b60eca6a35c85562d",
        source_license="No LICENSE file at pinned revision; internal source",
        adapter_path="adapters/pbr02-pbr04/runner.py",
        optional_runtime="NumPy and SciPy",
        limitations=("CO2 gas transfer is deliberately disabled pending carbonate speciation.", "Lumped thermal and optical assumptions require calibration and validation."),
    ),
    ModelDescriptor(
        model_id="PBR-03",
        display_name="PBR-03 KaiABC circadian phase oscillator",
        engine="GAIAGENESIS PBR-Digital-Biosphere adapter",
        scenario_domains=("underwater_pbr_candidate", "controlled_environment"),
        crop_or_subject=("Synechococcus elongatus PCC 7942",),
        capabilities=("circadian_phase", "light_dark_phase_response"),
        native_time_basis="hours",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="no canonical resource fluxes",
        source_repository="https://github.com/mikerr001/PBR-Digital-Biosphere",
        source_revision="465946b5557d85f452b0ee6b60eca6a35c85562d",
        source_license="No LICENSE file at pinned revision; internal source",
        adapter_path="adapters/pbr03/runner.py",
        optional_runtime="Python standard library",
        limitations=("Organism-scoped oscillator scaffold; not a growth, productivity or life-support model.", "Phase-response parameters require literature and experimental provenance."),
    ),
    ModelDescriptor(
        model_id="PBR-05",
        display_name="PBR-05 read-only supervisory recommendations",
        engine="GAIAGENESIS PBR-Digital-Biosphere adapter",
        scenario_domains=("underwater_pbr_candidate", "controlled_environment"),
        crop_or_subject=("photobioreactor supervisory monitoring",),
        capabilities=("sensor_quality_checks", "operating_band_monitoring", "read_only_recommendations"),
        native_time_basis="snapshot / seconds",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="not applicable; no physical resource fluxes",
        source_repository="https://github.com/mikerr001/PBR-Digital-Biosphere",
        source_revision="465946b5557d85f452b0ee6b60eca6a35c85562d",
        source_license="No LICENSE file at pinned revision; internal source",
        adapter_path="adapters/pbr05/runner.py",
        optional_runtime="Python standard library",
        limitations=("Recommendations only; never issues actuator commands.", "Not a certified safety interlock or validated controller."),
    ),
    ModelDescriptor(
        model_id="PBR-06",
        display_name="PBR-06 constant-flux habitat inventory ledger",
        engine="GAIAGENESIS PBR-Digital-Biosphere adapter",
        scenario_domains=("underwater_habitat_candidate", "mars_reference"),
        crop_or_subject=("habitat resource inventories",),
        capabilities=("constant_flux_inventory", "C_N_P_O_H2O_snapshot_mapping"),
        native_time_basis="days",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ACCOUNTING_ONLY",
        canonical_mapping="C/N/P/O/H2O inventory snapshot mapping; fluxes are user-specified constants",
        source_repository="https://github.com/mikerr001/PBR-Digital-Biosphere",
        source_revision="465946b5557d85f452b0ee6b60eca6a35c85562d",
        source_license="No LICENSE file at pinned revision; internal source",
        adapter_path="adapters/pbr06/runner.py",
        optional_runtime="Python standard library",
        limitations=("Constant-flux accounting ledger, not dynamic life-support physiology.", "No human safety or mission-duration validation."),
    ),
    ModelDescriptor(
        model_id="SIMOC-ABM",
        display_name="SIMOC agent-based habitat simulator",
        engine="Python agent-based simulation",
        scenario_domains=("underwater_habitat_candidate", "mars_reference"),
        crop_or_subject=("habitat agents and life-support resources",),
        capabilities=("agent_based_habitat_simulation", "resource_interaction", "scenario_presets"),
        native_time_basis="upstream simulation step / hours",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="disabled pending variable, unit and process-boundary audit",
        source_repository="https://github.com/overthesun/simoc-abm",
        source_revision="d77f44f1f76e78de3d4686c34497288f1eadaa6b",
        source_license="GPL-3.0; redistribution/admission review pending",
        adapter_path="adapters/simoc-abm/runner.py",
        optional_runtime="SIMOC optional Python dependencies",
        limitations=("Habitat agent model; not a validated underwater biosphere.", "GPL-3.0 source requires deliberate distribution and licence review."),
    ),
    ModelDescriptor(
        model_id="CNW_GRASS_ADEL_WHEAT",
        display_name="CNW-Grass ADEL-Wheat / Soissons reference",
        engine="OpenAlea / CNW-Grass",
        scenario_domains=("field_crop_reference", "kenya_asal_research_candidate"),
        crop_or_subject=("wheat cultivar Soissons",),
        capabilities=("plant_architecture", "field_crop_hydraulics", "C_N_water_state_outputs"),
        native_time_basis="hours",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="limited C/N/water state outputs; no phosphorus state",
        source_repository="https://github.com/openalea/cnwgrass",
        source_revision="b1967a170582bacf99c84646b9c7177ba732ef07",
        source_license="See pinned upstream project licence",
        adapter_path="adapters/cnwgrass/runner.py",
        optional_runtime="Isolated OpenAlea conda environment",
        limitations=("Field/soil wheat reference profile; not lettuce, hydroponic or underwater crop physiology.", "Not calibrated or validated for Kenyan ASAL."),
    ),
    ModelDescriptor(
        model_id="CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1",
        display_name="CCMP1629 Series 4A empirical growth response",
        engine="GAIAGENESIS empirical data-analysis adapter",
        scenario_domains=("controlled_environment", "underwater_pbr_candidate"),
        crop_or_subject=("Synechococcus elongatus CCMP1629",),
        capabilities=("measured_cell_growth_response", "empirical_factorial_response_fit", "PSII_LC3_quantum_yield", "dataset_provenance"),
        native_time_basis="daily cell-concentration observations; derived specific growth rate per day",
        execution_status="adapter_implemented",
        maturity="TESTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="disabled; no O2, carbon gas-transfer or crop nutrient flux inference",
        source_repository="https://www.bco-dmo.org/dataset/807327",
        source_revision="BCO-DMO Series 4A DOI set; raw SHA-256 recorded in each run",
        source_license="CC-BY-4.0",
        adapter_path="adapters/ccmp1629_series4a/runner.py",
        optional_runtime="Python standard library",
        limitations=(
            "Additive categorical empirical response; not a mechanistic growth-kinetics model.",
            "Applies only to Synechococcus elongatus CCMP1629 and the measured Series 4A artificial-seawater protocol.",
            "Internal tube-replicate holdout only; independent experiment validation has not been performed.",
            "No extrapolation beyond measured temperature, irradiance and CO2 treatment levels.",
            "PSII quantum yields are not direct oxygen evolution or carbon fixation rates; no ETR conversion is applied.",
            "No transfer to PCC 7942 and no mapping to canonical oxygen or crop nutrient fluxes.",
        ),
    ),
    ModelDescriptor(
        model_id="GAIAGENESIS_THERMAL_RC_V1",
        display_name="GAIAGENESIS single-zone thermal RC screening",
        engine="Python standard library",
        scenario_domains=("generic", "underwater_candidate", "kenya_asal_candidate"),
        crop_or_subject=("single thermal zone",),
        capabilities=("lumped_thermal_energy_balance", "transient_temperature_screening"),
        native_time_basis="seconds",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="thermal energy output only; no elemental resource flux mapping",
        source_repository=None,
        source_revision=None,
        source_license="UNSPECIFIED; repository-level licence file absent",
        adapter_path="adapters/thermal_rc/runner.py",
        optional_runtime="Python standard library",
        limitations=(
            "Single well-mixed zone with constant declared UA, thermal capacitance, ambient temperature and heat loads.",
            "No radiation, moisture, evapotranspiration, multi-zone airflow, thermal bridges, structural response or CFD.",
            "No calibration or validation evidence is bundled; inputs must be supplied with provenance.",
        ),
    ),
    ModelDescriptor(
        model_id="GAIAGENESIS_ENGINEERING_SCREENING_V1",
        display_name="GAIAGENESIS hydrostatic, buoyancy and pipe-loss screening",
        engine="Python standard library",
        scenario_domains=("underwater_candidate", "kenya_asal_candidate", "generic"),
        crop_or_subject=("enclosure deployment and fluid transfer",),
        capabilities=("hydrostatic_pressure_screening", "buoyancy_screening", "darcy_weisbach_pipe_loss"),
        native_time_basis="static steady-state",
        execution_status="adapter_implemented",
        maturity="IMPLEMENTED",
        execution_profile="ARCH_EXPLORE",
        canonical_mapping="pressure, force and hydraulic loss outputs; no elemental resource flux mapping",
        source_repository=None,
        source_revision=None,
        source_license="UNSPECIFIED; repository-level licence file absent",
        adapter_path="adapters/engineering_screening/runner.py",
        optional_runtime="Python standard library",
        limitations=(
            "Static hydrostatic and buoyancy calculations; no pressure-vessel, anchor, tether or structural analysis.",
            "Steady single-pipe Darcy-Weisbach screening; no pump/network solver, transients, cavitation or two-phase flow.",
            "No calibration or validation evidence is bundled.",
        ),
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
