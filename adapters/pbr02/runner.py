"""PBR-02 adapter for the isolated PBR-Digital-Biosphere source submodule."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
from typing import Any,Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION,validate_request
from gaiagenesis.coupling.pbr_mapping import pbr02_row_to_state_vector
ADAPTER_ID="pbr02"; ADAPTER_VERSION="0.1.0"
SOURCE_REVISION="465946b5557d85f452b0ee6b60eca6a35c85562d"
PARAMETER_KEYS={"mu_max","decay","k_light","k_n","k_p","k_c","respiration","respiratory_quotient","photosynthetic_quotient","q_c","q_n","q_p"}
INITIAL_KEYS={"biomass","dic","oxygen","nitrogen","phosphorus"}
ENVIRONMENT_KEYS={"temperature_c","irradiance","photoperiod_hours","day_hours"}
SOLVER_KEYS={"method","rtol","atol"}
def _finite_map(values:dict,label:str)->None:
    for name,number in values.items():
        if isinstance(number,bool) or not isinstance(number,(int,float)) or not math.isfinite(number):
            raise ValueError(f"{label}.{name} must be finite numeric data.")
def _validate_config(config:Any)->dict:
    required={"duration_days","points","initial_state","environment","parameters","solver","culture_volume_l","liquid_density_kg_m3","evidence_class"}
    if not isinstance(config,dict) or set(config)!=required: raise ValueError(f"PBR-02 config must contain exactly: {', '.join(sorted(required))}.")
    duration=config["duration_days"]; points=config["points"]
    for key in ("culture_volume_l","liquid_density_kg_m3"):
        value=config[key]
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<=0: raise ValueError(f"{key} must be finite and > 0.")
    if config["evidence_class"] not in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}: raise ValueError("evidence_class is not supported.")
    if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<=0: raise ValueError("duration_days must be finite and greater than zero.")
    if isinstance(points,bool) or not isinstance(points,int) or points<2: raise ValueError("points must be an integer >= 2.")
    for key,expected in (("initial_state",INITIAL_KEYS),("environment",ENVIRONMENT_KEYS),("parameters",PARAMETER_KEYS),("solver",SOLVER_KEYS)):
        value=config[key]
        if not isinstance(value,dict) or set(value)!=expected: raise ValueError(f"{key} must contain exactly: {', '.join(sorted(expected))}.")
    _finite_map(config["initial_state"],"initial_state")
    _finite_map(config["environment"],"environment")
    _finite_map(config["parameters"],"parameters")
    solver=config["solver"]
    if not isinstance(solver["method"],str) or solver["method"] not in ("RK45","RK23","DOP853","Radau","BDF","LSODA"):
        raise ValueError("solver.method is unsupported.")
    _finite_map({"rtol":solver["rtol"],"atol":solver["atol"]},"solver")
    if any(v<0 for v in config["initial_state"].values()): raise ValueError("initial state values must be non-negative.")
    env=config["environment"]
    if env["irradiance"]<0 or env["day_hours"]<=0 or not 0<=env["photoperiod_hours"]<=env["day_hours"]: raise ValueError("environment irradiance/photoperiod values are outside their valid domain.")
    params=config["parameters"]
    if any(v<0 for v in params.values()): raise ValueError("PBR-02 parameters must be non-negative.")
    if any(params[k]<=0 for k in ("mu_max","k_light","k_n","k_p","k_c","respiratory_quotient","photosynthetic_quotient","q_c","q_n","q_p")):
        raise ValueError("PBR-02 saturation, quota and quotient parameters must be greater than zero.")
    if solver["rtol"]<=0 or solver["atol"]<=0: raise ValueError("solver tolerances must be greater than zero.")
    return config
def _load_runner():
    root=Path(__file__).resolve().parents[2]; source=root/"tools"/"pbr-digital-biosphere"/"src"
    if not (source/"pbrbiosphere"/"simulate.py").is_file():
        raise RuntimeError("PBR-Digital-Biosphere submodule is not initialized; run git submodule update --init tools/pbr-digital-biosphere")
    sys.path.insert(0,str(source))
    from pbrbiosphere.config import Environment,InitialState,ModelParameters
    from pbrbiosphere.simulate import run_simulation
    def execute(config):
        params=ModelParameters(**config["parameters"]); initial=InitialState(**config["initial_state"]); environment=Environment(**config["environment"])
        params.validate(); initial.validate(); environment.validate()
        return run_simulation(days=config["duration_days"],points=config["points"],params=params,initial=initial,environment=environment,
          method=config["solver"]["method"],rtol=config["solver"]["rtol"],atol=config["solver"]["atol"])
    return execute
def execute_request(request:dict[str,Any],simulation_runner:Callable[[dict],Any]|None=None)->dict[str,Any]:
    validate_request(request); params=request["params"]
    if set(params)!={"config"}: raise ValueError("PBR-02 adapter params must contain only config.")
    config=_validate_config(params["config"]); frame=(simulation_runner or _load_runner())(config)
    rows=frame.to_dict(orient="records")
    if not isinstance(rows,list) or not rows or any(not isinstance(row,dict) for row in rows): raise ValueError("PBR-02 simulation returned no valid record rows.")
    canonical=json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    return {"contract_version":CONTRACT_VERSION,"run_id":request["run_id"],"status":"success",
      "result":{"engine":"PBR-02","model_id":"REDUCED_WELL_MIXED_ALGAL_CULTURE","row_count":len(rows),"rows":rows,"final_state":rows[-1],
        "result_sha256":hashlib.sha256(canonical).hexdigest(),"time_unit":"day",
        "canonical_state":pbr02_row_to_state_vector(rows[-1],state_id=request["run_id"]+":final",culture_volume_l=config["culture_volume_l"],
          liquid_density_kg_m3=config["liquid_density_kg_m3"],quotas_mmol_gdw={k:config["parameters"][k] for k in ("q_c","q_n","q_p")},
          evidence_class=config["evidence_class"]).to_dict(),
        "canonical_state_mapping":{"basis":"mmol element/L and biomass gDW/L multiplied by mmol element/gDW quotas; mass converted using elemental molar masses.","water":"culture_volume_l times liquid_density_kg_m3","snapshot_only":True},
        "state_units":{"biomass_gDW_L":"g dry weight/L","dic_mmolC_L":"mmol C/L","oxygen_mmol_L":"mmol O2/L","nitrogen_mmol_L":"mmol N/L","phosphorus_mmol_L":"mmol P/L"}},
      "diagnostics":[{"severity":"warning","code":"PBR02_REDUCED_MODEL","message":"Well-mixed culture model only; no gas headspace, kLa transfer, flat-panel geometry, crop growth or habitat coupling is executed by this adapter."},
        {"severity":"warning","code":"BIOLOGICAL_EVIDENCE_NOT_ASSESSED","message":"The adapter run is software-executable, but its parameter evidence and predictive validity are not assessed by this run."}],
      "provenance":{"adapter_id":ADAPTER_ID,"adapter_version":ADAPTER_VERSION,"source_repository":"https://github.com/mikerr001/PBR-Digital-Biosphere",
        "source_revision":SOURCE_REVISION,"source_package_version":"0.1.0","upstream_status":"pending_admission","model_maturity":"IMPLEMENTED","evidence_status":"NOT_ASSESSED","execution_profile":"ARCH_EXPLORE"}}
def main()->int:
    try:
        response=execute_request(json.load(sys.stdin)); sys.stdout.write(json.dumps(response,sort_keys=True,allow_nan=False)+"\n"); return 0
    except Exception as exc:
        sys.stderr.write(f"PBR-02 adapter failed closed: {type(exc).__name__}: {exc}\n"); return 2
if __name__=="__main__": raise SystemExit(main())
