"""PBR-02/PBR-04 coupled reactor adapter from the isolated internal model source."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
from typing import Any,Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION,validate_request
from gaiagenesis.coupling.pbr_mapping import pbr02_row_to_state_vector
SOURCE_REVISION="465946b5557d85f452b0ee6b60eca6a35c85562d"
BIO_KEYS={"mu_max","decay","k_light","k_n","k_p","k_c","respiration","respiratory_quotient","photosynthetic_quotient","q_c","q_n","q_p"}
INITIAL_BIO_KEYS={"biomass","dic","oxygen","nitrogen","phosphorus"}
ENV_KEYS={"temperature_c","irradiance","photoperiod_hours","day_hours"}
GEOMETRY_KEYS={"width_m","height_m","optical_path_m","liquid_volume_l","headspace_volume_l","illuminated_faces"}
GAS_KEYS={"kla_o2_per_day","kla_co2_per_day","henry_o2_mmol_l_bar","henry_co2_mmol_l_bar"}
THERMAL_KEYS={"liquid_density_kg_m3","liquid_heat_capacity_j_kg_k","overall_heat_transfer_w_k","absorbed_fraction","metabolic_heat_w"}
def _finite_map(values:dict,label:str)->None:
    for name,value in values.items():
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
            raise ValueError(f"{label}.{name} must be finite numeric data.")
def _validate_config(c:Any)->dict:
    required={"duration_days","points","geometry","gas","thermal","parameters","initial_state","environment",
      "biomass_attenuation_m2_kgdw","incident_irradiance_w_m2","ambient_temperature_c","background_attenuation_m","geometry_tolerance","evidence_class"}
    if not isinstance(c,dict) or set(c)!=required: raise ValueError(f"PBR-02/PBR-04 config must contain exactly: {', '.join(sorted(required))}.")
    if isinstance(c["duration_days"],bool) or not isinstance(c["duration_days"],(int,float)) or not math.isfinite(c["duration_days"]) or c["duration_days"]<=0:
        raise ValueError("duration_days must be finite and > 0.")
    if isinstance(c["points"],bool) or not isinstance(c["points"],int) or c["points"]<2: raise ValueError("points must be integer >= 2.")
    nested=(("geometry",GEOMETRY_KEYS),("gas",GAS_KEYS),("thermal",THERMAL_KEYS),("parameters",BIO_KEYS),("environment",ENV_KEYS))
    for key,expected in nested:
        if not isinstance(c[key],dict) or set(c[key])!=expected: raise ValueError(f"{key} must contain exactly: {', '.join(sorted(expected))}.")
        _finite_map(c[key],key)
    state=c["initial_state"]
    if not isinstance(state,dict) or set(state)!={"biology","headspace_oxygen_mmol","temperature_c"}: raise ValueError("initial_state must contain biology, headspace_oxygen_mmol and temperature_c.")
    if not isinstance(state["biology"],dict) or set(state["biology"])!=INITIAL_BIO_KEYS: raise ValueError("initial_state.biology has invalid fields.")
    _finite_map(state["biology"],"initial_state.biology")
    _finite_map({"headspace_oxygen_mmol":state["headspace_oxygen_mmol"],"temperature_c":state["temperature_c"]},"initial_state")
    for key in ("biomass_attenuation_m2_kgdw","incident_irradiance_w_m2","ambient_temperature_c","background_attenuation_m","geometry_tolerance"):
        _finite_map({key:c[key]},"config")
    if c["points"]<2: raise ValueError("points must be >= 2.")
    if c["evidence_class"] not in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}: raise ValueError("evidence_class is not supported.")
    if any(v<0 for v in state["biology"].values()) or state["headspace_oxygen_mmol"]<0: raise ValueError("initial biological and headspace inventories must be non-negative.")
    env=c["environment"]
    if env["irradiance"]<0 or env["day_hours"]<=0 or not 0<=env["photoperiod_hours"]<=env["day_hours"]: raise ValueError("environment light schedule is invalid.")
    geom=c["geometry"]
    if geom["illuminated_faces"] not in (1,2): raise ValueError("geometry.illuminated_faces must be 1 or 2.")
    if any(geom[k]<=0 for k in ("width_m","height_m","optical_path_m","liquid_volume_l","headspace_volume_l")): raise ValueError("geometry dimensions and volumes must be > 0.")
    if any(v<0 for v in c["gas"].values()): raise ValueError("gas transfer parameters must be non-negative.")
    if c["thermal"]["liquid_density_kg_m3"]<=0 or c["thermal"]["liquid_heat_capacity_j_kg_k"]<=0: raise ValueError("thermal density and heat capacity must be > 0.")
    if c["thermal"]["overall_heat_transfer_w_k"]<0 or c["thermal"]["metabolic_heat_w"]<0 or not 0<=c["thermal"]["absorbed_fraction"]<=1: raise ValueError("thermal parameters are outside their valid domain.")
    if c["ambient_temperature_c"]<=-273.15 or state["temperature_c"]<=-273.15: raise ValueError("temperatures must be above absolute zero.")
    if c["incident_irradiance_w_m2"]<0 or c["biomass_attenuation_m2_kgdw"]<0 or c["background_attenuation_m"]<0 or c["geometry_tolerance"]<=0:
        raise ValueError("optical, irradiance and geometry tolerance values are outside their valid domain.")
    p=c["parameters"]
    if any(v<0 for v in p.values()) or any(p[k]<=0 for k in ("mu_max","k_light","k_n","k_p","k_c","respiratory_quotient","photosynthetic_quotient","q_c","q_n","q_p")):
        raise ValueError("biological parameters are outside their valid domain.")
    return c
def _load_runner():
    root=Path(__file__).resolve().parents[2]; source=root/"tools"/"pbr-digital-biosphere"/"src"
    if not (source/"pbrbiosphere"/"integration"/"coupled.py").is_file():
        raise RuntimeError("PBR-Digital-Biosphere submodule is not initialized.")
    sys.path.insert(0,str(source))
    from pbrbiosphere.config import Environment,InitialState,ModelParameters
    from pbrbiosphere.integration.coupled import CoupledInitialState,run_coupled_simulation
    from pbrbiosphere.reactor.geometry import FlatPanelGeometry
    from pbrbiosphere.reactor.gas_transfer import GasTransferParameters
    from pbrbiosphere.reactor.thermal import ThermalParameters
    def execute(c):
        return run_coupled_simulation(days=c["duration_days"],points=c["points"],
          geometry=FlatPanelGeometry(**c["geometry"]),gas=GasTransferParameters(**c["gas"]),
          thermal=ThermalParameters(**c["thermal"]),biomass_attenuation_m2_kgdw=c["biomass_attenuation_m2_kgdw"],
          incident_irradiance_w_m2=c["incident_irradiance_w_m2"],ambient_temperature_c=c["ambient_temperature_c"],
          background_attenuation_m=c["background_attenuation_m"],geometry_tolerance=c["geometry_tolerance"],
          params=ModelParameters(**c["parameters"]),
          initial=CoupledInitialState(biology=InitialState(**c["initial_state"]["biology"]),
            headspace_oxygen_mmol=c["initial_state"]["headspace_oxygen_mmol"],temperature_c=c["initial_state"]["temperature_c"]),
          environment=Environment(**c["environment"]))
    return execute
def execute_request(request:dict[str,Any],simulation_runner:Callable[[dict],Any]|None=None)->dict[str,Any]:
    validate_request(request)
    if set(request["params"])!={"config"}: raise ValueError("PBR-02/PBR-04 adapter params must contain only config.")
    c=_validate_config(request["params"]["config"]); frame=(simulation_runner or _load_runner())(c)
    rows=frame.to_dict(orient="records")
    if not isinstance(rows,list) or not rows or any(not isinstance(row,dict) for row in rows): raise ValueError("PBR-02/PBR-04 simulation returned no valid rows.")
    encoded=json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    final=rows[-1]
    return {"contract_version":CONTRACT_VERSION,"run_id":request["run_id"],"status":"success",
      "result":{"engine":"PBR-02/PBR-04","model_id":"COUPLED_FLAT_PANEL_ALGAL_REACTOR","row_count":len(rows),"rows":rows,
        "final_state":final,"result_sha256":hashlib.sha256(encoded).hexdigest(),
        "coupling":{"optics":"ENABLED","oxygen_liquid_headspace_transfer":"ENABLED","lumped_thermal":"ENABLED",
          "carbon_gas_transfer":"DISABLED_PENDING_CARBONATE_SPECIATION","crop_growth":"NOT_INCLUDED"},
        "geometry_volume_closure_relative_error":float(final["geometry_volume_closure_relative_error"]),
        "canonical_state":pbr02_row_to_state_vector(final,state_id=request["run_id"]+":final",culture_volume_l=c["geometry"]["liquid_volume_l"],
          liquid_density_kg_m3=c["thermal"]["liquid_density_kg_m3"],quotas_mmol_gdw={k:c["parameters"][k] for k in ("q_c","q_n","q_p")},
          evidence_class=c["evidence_class"],headspace_oxygen_mmol=final["headspace_oxygen_mmol"]).to_dict(),
        "canonical_state_mapping":{"basis":"PBR-02 concentrations and biomass quotas converted to elemental mass; PBR-04 headspace O2 converted to elemental oxygen mass.","water":"liquid_volume_l times liquid_density_kg_m3","snapshot_only":True},
        "time_unit":"day"},
      "diagnostics":[
        {"severity":"warning","code":"CO2_TRANSFER_DISABLED","message":"CO2 gas transfer is deliberately disabled: PBR-02 DIC and molecular dissolved CO2 are not interchangeable without carbonate speciation and alkalinity."},
        {"severity":"warning","code":"MODEL_EVIDENCE_NOT_ASSESSED","message":"This run verifies software execution only. Parameters and predictive validity are not assessed."},
        {"severity":"warning","code":"STRUCTURAL_MODEL_NOT_INCLUDED","message":"Flat-panel geometry closure is checked; pressure-boundary, structural and deployment safety are not modelled."}],
      "provenance":{"adapter_id":"pbr02-pbr04","adapter_version":"0.1.0","upstream_status":"pending_admission",
        "source_repository":"https://github.com/mikerr001/PBR-Digital-Biosphere","source_revision":SOURCE_REVISION,
        "source_package_version":"0.1.0","model_maturity":"IMPLEMENTED","evidence_status":"NOT_ASSESSED","execution_profile":"ARCH_EXPLORE"}}
def main()->int:
    try:
        response=execute_request(json.load(sys.stdin)); sys.stdout.write(json.dumps(response,sort_keys=True,allow_nan=False)+"\n"); return 0
    except Exception as exc:
        sys.stderr.write(f"PBR-02/PBR-04 adapter failed closed: {type(exc).__name__}: {exc}\n"); return 2
if __name__=="__main__": raise SystemExit(main())
