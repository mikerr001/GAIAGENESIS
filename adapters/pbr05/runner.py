"""Read-only PBR supervisory recommendation adapter; never actuates."""
from __future__ import annotations
import json,math,sys
from dataclasses import asdict
from pathlib import Path
from typing import Any,Callable
from gaiagenesis.adapters.contracts import CONTRACT_VERSION,validate_request
SOURCE_REVISION="465946b5557d85f452b0ee6b60eca6a35c85562d"
LIMIT_KEYS={"temperature_low_c","temperature_high_c","dissolved_o2_low_mmol_l","dissolved_o2_high_mmol_l","par_low_umol_m2_s","par_high_umol_m2_s","max_light_fraction","max_gas_flow_fraction","max_cooling_fraction","deadband_fraction","max_sensor_age_s"}
SNAPSHOT_KEYS={"temperature_c","dissolved_o2_mmol_l","par_umol_m2_s","age_s","valid","alarm"}
def _validate(c:Any)->dict:
    if not isinstance(c,dict) or set(c)!={"limits","snapshot","evidence_class"}: raise ValueError("PBR-05 config must contain limits, snapshot and evidence_class.")
    if not isinstance(c["limits"],dict) or set(c["limits"])!=LIMIT_KEYS: raise ValueError("limits must contain all configured operating bands and actuator bounds.")
    if not isinstance(c["snapshot"],dict) or set(c["snapshot"])!=SNAPSHOT_KEYS: raise ValueError("snapshot must contain all synchronized sensor fields.")
    for k,v in c["limits"].items():
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError(f"limits.{k} must be finite numeric.")
    for k in ("age_s",):
        v=c["snapshot"][k]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError(f"snapshot.{k} must be finite numeric.")
    for k in ("temperature_c","dissolved_o2_mmol_l","par_umol_m2_s"):
        v=c["snapshot"][k]
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v)): raise ValueError(f"snapshot.{k} must be finite numeric or null.")
    if not isinstance(c["snapshot"]["valid"],bool) or not isinstance(c["snapshot"]["alarm"],bool): raise ValueError("snapshot valid/alarm flags must be boolean.")
    if c["evidence_class"] not in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}: raise ValueError("evidence_class is unsupported.")
    return c
def _load_decider():
    root=Path(__file__).resolve().parents[2]; source=root/"tools"/"pbr-digital-biosphere"/"src"
    if not (source/"pbrbiosphere"/"control"/"supervisor.py").is_file(): raise RuntimeError("PBR source submodule is not initialized.")
    sys.path.insert(0,str(source))
    from pbrbiosphere.control.supervisor import ControlLimits,SensorSnapshot,decide
    def run(c):
        limits=ControlLimits(**c["limits"]); snapshot=SensorSnapshot(**c["snapshot"])
        return asdict(decide(snapshot,limits))
    return run
def execute_request(request:dict[str,Any],decision_runner:Callable[[dict],dict]|None=None)->dict[str,Any]:
    validate_request(request)
    if set(request["params"])!={"config"}: raise ValueError("PBR-05 adapter params must contain only config.")
    c=_validate(request["params"]["config"]); decision=(decision_runner or _load_decider())(c)
    if not isinstance(decision,dict): raise ValueError("PBR-05 decision runner must return an object.")
    if decision.get("automatic_actuation_permitted") is not False: raise ValueError("PBR-05 adapter rejects any automatic actuation permission.")
    return {"contract_version":CONTRACT_VERSION,"run_id":request["run_id"],"status":"success",
      "result":{"engine":"PBR-05","decision":decision,"actuator_commands_issued":False},
      "diagnostics":[{"severity":"warning","code":"NOT_A_SAFETY_INTERLOCK","message":"This bounded recommendation model is not a safety interlock, certified controller or actuator driver."},
        {"severity":"warning","code":"OPERATOR_CONFIRMATION_REQUIRED","message":"All recommendations require operator review; no device command is issued."}],
      "provenance":{"adapter_id":"pbr05","adapter_version":"0.1.0","upstream_status":"pending_admission","source_repository":"https://github.com/mikerr001/PBR-Digital-Biosphere",
        "source_revision":SOURCE_REVISION,"source_package_version":"0.1.0","evidence_status":"NOT_ASSESSED","execution_profile":"ARCH_EXPLORE"}}
def main()->int:
    try: sys.stdout.write(json.dumps(execute_request(json.load(sys.stdin)),sort_keys=True,allow_nan=False)+"\n"); return 0
    except Exception as exc: sys.stderr.write(f"PBR-05 adapter failed closed: {type(exc).__name__}: {exc}\n"); return 2
if __name__=="__main__": raise SystemExit(main())
