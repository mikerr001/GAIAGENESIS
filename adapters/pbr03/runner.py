"""Organism-scoped KaiABC phase-oscillator adapter."""
from __future__ import annotations
import json,math,sys
from pathlib import Path
from typing import Any,Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION,validate_request
SOURCE_REVISION="465946b5557d85f452b0ee6b60eca6a35c85562d"
ORGANISM="Synechococcus elongatus PCC 7942"
PARAM_KEYS={"intrinsic_period_hours","initial_phase_hours","prc_bins","light_prc_hours","dark_prc_hours","morning_output_start_hours","morning_output_end_hours","output_transition_hours"}
def _validate(c:Any)->dict:
    required={"organism_id","duration_hours","sample_interval_hours","transitions","parameters","evidence_class"}
    if not isinstance(c,dict) or set(c)!=required: raise ValueError("PBR-03 config has invalid fields.")
    if c["organism_id"]!=ORGANISM: raise ValueError("PBR-03 KaiABC phase model is scoped only to Synechococcus elongatus PCC 7942.")
    for k in ("duration_hours","sample_interval_hours"):
        v=c[k]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0: raise ValueError(f"{k} must be finite and > 0.")
    if c["evidence_class"] not in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}: raise ValueError("evidence_class is unsupported.")
    p=c["parameters"]
    if not isinstance(p,dict) or set(p)!=PARAM_KEYS: raise ValueError("parameters must contain all PBR-03 phase parameters.")
    for k,v in p.items():
        if k in ("light_prc_hours","dark_prc_hours"):
            if not isinstance(v,list) or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in v): raise ValueError(f"{k} must be a finite numeric array.")
        elif isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError(f"parameters.{k} must be finite numeric.")
    bins=p["prc_bins"]\n    if isinstance(bins,bool) or not isinstance(bins,int) or bins<4: raise ValueError("prc_bins must be an integer >= 4.")\n    if len(p["light_prc_hours"])!=bins or len(p["dark_prc_hours"])!=bins: raise ValueError("light and dark PRCs must each match prc_bins.")\n    if p["intrinsic_period_hours"]<=0 or p["output_transition_hours"]<=0 or not (0<=p["morning_output_start_hours"]<p["morning_output_end_hours"]<=p["intrinsic_period_hours"]): raise ValueError("PBR-03 phase window or period is invalid.")\n    if not isinstance(c["transitions"],list): raise ValueError("transitions must be a list.")
    for i,t in enumerate(c["transitions"]):
        if not isinstance(t,dict) or set(t)!={"time_hours","light_on"} or isinstance(t["time_hours"],bool) or not isinstance(t["time_hours"],(int,float)) or not math.isfinite(t["time_hours"]) or t["time_hours"]<0 or not isinstance(t["light_on"],bool):
            raise ValueError(f"transitions[{i}] is invalid.")
    return c
def _load_runner():
    root=Path(__file__).resolve().parents[2]; source=root/"tools"/"pbr-digital-biosphere"/"src"
    if not (source/"pbrbiosphere"/"circadian"/"model.py").is_file(): raise RuntimeError("PBR source submodule is not initialized.")
    sys.path.insert(0,str(source))
    from pbrbiosphere.circadian.model import CircadianParameters,LightTransition,simulate_circadian
    def run(c):
        values=dict(c["parameters"]); values["light_prc_hours"]=tuple(values["light_prc_hours"]); values["dark_prc_hours"]=tuple(values["dark_prc_hours"])
        params=CircadianParameters(**values); params.validate()
        transitions=[LightTransition(**item) for item in c["transitions"]]
        return simulate_circadian(c["duration_hours"],transitions,params,c["sample_interval_hours"])
    return run
def execute_request(request:dict[str,Any],simulation_runner:Callable[[dict],Any]|None=None)->dict[str,Any]:
    validate_request(request)
    if set(request["params"])!={"config"}: raise ValueError("PBR-03 adapter params must contain only config.")
    c=_validate(request["params"]["config"]); frame=(simulation_runner or _load_runner())(c); rows=frame.to_dict(orient="records")
    if not rows: raise ValueError("PBR-03 returned no rows.")
    return {"contract_version":CONTRACT_VERSION,"run_id":request["run_id"],"status":"success",
      "result":{"engine":"PBR-03","model_id":"KAIABC_PHASE_OSCILLATOR","organism_id":ORGANISM,"row_count":len(rows),"rows":rows,"final_state":rows[-1]},
      "diagnostics":[{"severity":"warning","code":"PHENOMENOLOGICAL_PHASE_MODEL","message":"Reduced empirical phase-response oscillator; not a molecular KaiA/KaiB/KaiC phosphorylation ODE."},
        {"severity":"warning","code":"ORGANISM_SCOPE","message":"This model is restricted to Synechococcus elongatus PCC 7942; do not transfer its PRCs to Phaeodactylum."},
        {"severity":"warning","code":"EVIDENCE_NOT_ASSESSED","message":"PRC parameters in the supplied run are not independently assessed."}],
      "provenance":{"adapter_id":"pbr03","adapter_version":"0.1.0","upstream_status":"pending_admission","source_repository":"https://github.com/mikerr001/PBR-Digital-Biosphere",
        "source_revision":SOURCE_REVISION,"source_package_version":"0.1.0","organism_id":ORGANISM,"evidence_status":"NOT_ASSESSED","execution_profile":"ARCH_EXPLORE"}}
def main()->int:
    try: sys.stdout.write(json.dumps(execute_request(json.load(sys.stdin)),sort_keys=True,allow_nan=False)+"\n"); return 0
    except Exception as exc: sys.stderr.write(f"PBR-03 adapter failed closed: {type(exc).__name__}: {exc}\n"); return 2
if __name__=="__main__": raise SystemExit(main())
