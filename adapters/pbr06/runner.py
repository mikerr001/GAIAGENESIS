"""Constant-flux habitat inventory adapter with canonical snapshot mapping."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
from typing import Any,Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION,validate_request
from gaiagenesis.coupling.pbr_mapping import habitat_row_to_state_vector
SOURCE_REVISION="465946b5557d85f452b0ee6b60eca6a35c85562d"
INITIAL_KEYS={"oxygen_mmol","carbon_dioxide_mmol","water_l","nitrogen_mmol","phosphorus_mmol"}
INPUT_KEYS={"o2_human_consumption_mmol_day","co2_human_generation_mmol_day","o2_microbe_consumption_mmol_day","co2_microbe_generation_mmol_day","o2_crop_net_mmol_day","co2_crop_net_mmol_day","o2_algae_net_mmol_day","co2_algae_net_mmol_day","o2_leak_loss_mmol_day","co2_leak_loss_mmol_day","water_net_l_day","nitrogen_net_mmol_day","phosphorus_net_mmol_day"}
def _finite_map(d,label):
    for k,v in d.items():
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError(f"{label}.{k} must be finite numeric.")
def _validate(c:Any)->dict:
    if not isinstance(c,dict) or set(c)!={"days","points","initial","inputs","liquid_density_kg_m3","evidence_class"}: raise ValueError("PBR-06 config has invalid fields.")
    if isinstance(c["days"],bool) or not isinstance(c["days"],(int,float)) or not math.isfinite(c["days"]) or c["days"]<=0: raise ValueError("days must be finite and > 0.")
    if isinstance(c["points"],bool) or not isinstance(c["points"],int) or c["points"]<2: raise ValueError("points must be integer >= 2.")
    for k,keys in (("initial",INITIAL_KEYS),("inputs",INPUT_KEYS)):
        if not isinstance(c[k],dict) or set(c[k])!=keys: raise ValueError(f"{k} has invalid fields.")
        _finite_map(c[k],k)
    if any(v<0 for v in c["initial"].values()): raise ValueError("initial inventories must be non-negative.")
    if c["liquid_density_kg_m3"]<=0 or not math.isfinite(c["liquid_density_kg_m3"]): raise ValueError("liquid_density_kg_m3 must be finite and > 0.")
    if c["evidence_class"] not in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}: raise ValueError("evidence_class is unsupported.")
    for k in ("o2_human_consumption_mmol_day","co2_human_generation_mmol_day","o2_microbe_consumption_mmol_day","co2_microbe_generation_mmol_day","o2_leak_loss_mmol_day","co2_leak_loss_mmol_day"):
        if c["inputs"][k]<0: raise ValueError(f"inputs.{k} must be non-negative.")
    return c
def _load_runner():
    root=Path(__file__).resolve().parents[2]; source=root/"tools"/"pbr-digital-biosphere"/"src"
    if not (source/"pbrbiosphere"/"habitat"/"balances.py").is_file(): raise RuntimeError("PBR source submodule is not initialized.")
    sys.path.insert(0,str(source))
    from pbrbiosphere.habitat.balances import HabitatInputs,HabitatState,simulate_habitat
    def run(c):
        initial=HabitatState(**c["initial"]); inputs=HabitatInputs(**c["inputs"])
        initial.validate(); inputs.validate()
        return simulate_habitat(c["days"],c["points"],initial,inputs)
    return run
def execute_request(request:dict[str,Any],simulation_runner:Callable[[dict],Any]|None=None)->dict[str,Any]:
    validate_request(request)
    if set(request["params"])!={"config"}: raise ValueError("PBR-06 adapter params must contain only config.")
    c=_validate(request["params"]["config"]); frame=(simulation_runner or _load_runner())(c); rows=frame.to_dict(orient="records")
    if not rows: raise ValueError("PBR-06 returned no rows.")
    state=habitat_row_to_state_vector(rows[-1],state_id=request["run_id"]+":final",
      liquid_density_kg_m3=c["liquid_density_kg_m3"],evidence_class=c["evidence_class"]).to_dict()
    encoded=json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return {"contract_version":CONTRACT_VERSION,"run_id":request["run_id"],"status":"success",
      "result":{"engine":"PBR-06","model_id":"CONSTANT_FLUX_HABITAT_INVENTORY","row_count":len(rows),"rows":rows,
        "final_state":rows[-1],"canonical_state":state,"result_sha256":hashlib.sha256(encoded).hexdigest(),"time_unit":"day"},
      "diagnostics":[{"severity":"warning","code":"CONSTANT_FLUX_LEDGER","message":"This is a constant-flux inventory scenario, not a closed-loop ecosystem or occupant-demand physiology model."},
        {"severity":"warning","code":"NOT_ATMOSPHERE_SAFETY_MODEL","message":"No pressure, partial-pressure, mixing, leakage uncertainty, sensor error or life-support safety claim is represented."}],
      "provenance":{"adapter_id":"pbr06","adapter_version":"0.1.0","upstream_status":"pending_admission","source_repository":"https://github.com/mikerr001/PBR-Digital-Biosphere",
        "source_revision":SOURCE_REVISION,"source_package_version":"0.1.0","evidence_status":"NOT_ASSESSED","execution_profile":"ARCH_EXPLORE"}}
def main()->int:
    try: sys.stdout.write(json.dumps(execute_request(json.load(sys.stdin)),sort_keys=True,allow_nan=False)+"\n"); return 0
    except Exception as exc: sys.stderr.write(f"PBR-06 adapter failed closed: {type(exc).__name__}: {exc}\n"); return 2
if __name__=="__main__": raise SystemExit(main())
