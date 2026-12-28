"""Conservative multi-inventory flow accounting (not a physical process solver)."""
from __future__ import annotations
from dataclasses import asdict,dataclass
import math,re
from typing import Any
from ..core.errors import ModelInputError
from ..core.units import inventory_factor,time_factor
_RATE_RE=re.compile(r"^([A-Za-z0-9]+)/(s|min|h|day)$")
@dataclass(frozen=True)
class NetworkResult:
    model_id:str
    duration:float
    time_unit:str
    inventories:list[dict[str,Any]]
    flows:list[dict[str,Any]]
    conservation_by_dimension:dict[str,dict[str,float]]
    conservation_passed:bool
    interpretation:str="GENERIC_ACCOUNTING_ONLY_NOT_A_PHYSICAL_PROCESS_MODEL"
    def to_dict(self)->dict[str,Any]: return asdict(self)
def _finite_nonnegative(value:Any,field:str)->float:
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value): raise ModelInputError(f"{field} must be finite numeric data.")
    if value<0: raise ModelInputError(f"{field} must be non-negative.")
    return float(value)
def run_inventory_network(data:dict[str,Any],source_registry:dict[str,Any]|None=None)->NetworkResult:
    """Apply constant-rate transfers; external flows are explicit and accounted."""
    allowed={"model_id","duration","time_unit","inventories","flows"}
    if not isinstance(data,dict): raise ModelInputError("Network input must be a JSON object.")
    if set(data)!=allowed: raise ModelInputError(f"Network input must contain exactly: {', '.join(sorted(allowed))}.")
    model_id=data["model_id"]
    if not isinstance(model_id,str) or not model_id.strip(): raise ModelInputError("model_id must be a non-empty string.")
    duration=_finite_nonnegative(data["duration"],"duration")
    if duration<=0: raise ModelInputError("duration must be greater than zero.")
    try: seconds=duration*time_factor(data["time_unit"])
    except (KeyError,ValueError,TypeError) as exc: raise ModelInputError(f"Invalid time_unit: {data.get('time_unit')!r}") from exc
    available_sources=None
    if source_registry is not None:
        from gaiagenesis.verification.evidence_registry import validate_source_registry
        try: available_sources={r["source_id"] for r in validate_source_registry(source_registry)["records"]}
        except Exception as exc: raise ModelInputError(f"Invalid source registry: {exc}") from exc
    classes={"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}
    def check_evidence(record:dict,label:str)->None:
        cls=record.get("evidence_class"); sid=record.get("source_id")
        if not isinstance(cls,str) or cls not in classes: raise ModelInputError(f"{label}.evidence_class must be one of the registered evidence classes.")
        if sid is not None and (not isinstance(sid,str) or not sid.strip()): raise ModelInputError(f"{label}.source_id must be a non-empty string when supplied.")
        if cls in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED"} and not sid: raise ModelInputError(f"{label} requires source_id for evidence class {cls}.")
        if sid:
            if available_sources is None: raise ModelInputError(f"{label} supplies source_id but no source_registry was provided.")
            if sid not in available_sources: raise ModelInputError(f"{label} references unknown source_id: {sid}")
    if not isinstance(data["inventories"],list) or not data["inventories"]: raise ModelInputError("inventories must be a non-empty list.")
    states={}; base={}
    for i,item in enumerate(data["inventories"]):
        keys={"inventory_id","initial_quantity","unit","evidence_class"}
        if not isinstance(item,dict) or set(item) not in (keys,keys|{"source_id"}): raise ModelInputError(f"inventories[{i}] must contain inventory_id, initial_quantity, unit, evidence_class, and optional source_id.")
        check_evidence(item,f"inventories[{i}]")
        ident=item["inventory_id"]
        if not isinstance(ident,str) or not ident.strip() or ident in states: raise ModelInputError(f"inventories[{i}].inventory_id must be unique and non-empty.")
        quantity=_finite_nonnegative(item["initial_quantity"],f"inventories[{i}].initial_quantity")
        try: dimension,factor=inventory_factor(item["unit"])
        except (ValueError,TypeError) as exc: raise ModelInputError(str(exc)) from exc
        states[ident]={"unit":item["unit"],"dimension":dimension,"factor":factor,"initial":quantity,"evidence_class":item["evidence_class"],"source_id":item.get("source_id")}
        base[ident]=quantity*factor
    if not isinstance(data["flows"],list): raise ModelInputError("flows must be a list.")
    seen=set(); flow_results=[]; external={}
    for i,flow in enumerate(data["flows"]):
        required={"flow_id","source_inventory","destination_inventory","rate","rate_unit","evidence_class"}
        if not isinstance(flow,dict) or set(flow) not in (required,required|{"source_id"}): raise ModelInputError(f"flows[{i}] must contain flow_id, endpoints, rate, rate_unit, evidence_class, and optional source_id.")
        check_evidence(flow,f"flows[{i}]")
        fid=flow["flow_id"]
        if not isinstance(fid,str) or not fid.strip() or fid in seen: raise ModelInputError(f"flows[{i}].flow_id must be unique and non-empty.")
        seen.add(fid); src,dst=flow["source_inventory"],flow["destination_inventory"]
        if src is not None and (not isinstance(src,str) or not src.strip()): raise ModelInputError(f"Flow {fid} source_inventory must be a known ID or null.")
        if dst is not None and (not isinstance(dst,str) or not dst.strip()): raise ModelInputError(f"Flow {fid} destination_inventory must be a known ID or null.")
        if src is None and dst is None: raise ModelInputError(f"Flow {fid} cannot have both endpoints external.")
        if src is not None and src not in states: raise ModelInputError(f"Flow {fid} references unknown source inventory {src!r}.")
        if dst is not None and dst not in states: raise ModelInputError(f"Flow {fid} references unknown destination inventory {dst!r}.")
        if src is not None and src==dst: raise ModelInputError(f"Flow {fid} cannot transfer an inventory to itself.")
        rate=_finite_nonnegative(flow["rate"],f"flows[{i}].rate")
        match=_RATE_RE.fullmatch(flow["rate_unit"]) if isinstance(flow["rate_unit"],str) else None
        if not match: raise ModelInputError(f"Flow {fid} rate_unit must have form '<unit>/<time-unit>'.")
        try: dim,factor=inventory_factor(match.group(1)); flow_seconds=time_factor(match.group(2))
        except ValueError as exc: raise ModelInputError(str(exc)) from exc
        for endpoint in (src,dst):
            if endpoint is not None and dim!=states[endpoint]["dimension"]:
                raise ModelInputError(f"Flow {fid} has dimension {dim}; inventory {endpoint} requires {states[endpoint]['dimension']}.")
        quantity=rate*factor*seconds/flow_seconds
        if src is not None: base[src]-=quantity
        if dst is not None: base[dst]+=quantity
        if src is None or dst is None:
            dim_name=states[dst if src is None else src]["dimension"]
            external[dim_name]=external.get(dim_name,0.0)+(quantity if src is None else -quantity)
        flow_results.append({"flow_id":fid,"source_inventory":src,"destination_inventory":dst,"rate":rate,"rate_unit":flow["rate_unit"],
          "transferred_base_quantity":quantity,"evidence_class":flow["evidence_class"],"source_id":flow.get("source_id"),
          "flow_type":"INTERNAL" if src is not None and dst is not None else ("EXTERNAL_INPUT" if src is None else "EXTERNAL_OUTPUT")})
    inventory_results=[]
    for ident,item in states.items():
        final=base[ident]; tolerance=max(1e-12,abs(item["initial"]*item["factor"])*1e-12)
        if final < -tolerance: raise ModelInputError(f"Network overdraws inventory {ident}: final quantity {final/item['factor']:.12g} {item['unit']}.")
        if final<0: final=0.0
        inventory_results.append({"inventory_id":ident,"initial_quantity":item["initial"],"final_quantity":final/item["factor"],"unit":item["unit"],
          "initial_base_quantity":item["initial"]*item["factor"],"final_base_quantity":final,"evidence_class":item["evidence_class"],"source_id":item["source_id"]})
    conservation={}; passed=True
    for dim in sorted({item["dimension"] for item in states.values()}):
        initial=sum(item["initial"]*item["factor"] for item in states.values() if item["dimension"]==dim)
        final=sum(item["final_base_quantity"] for item in inventory_results if states[item["inventory_id"]]["dimension"]==dim)
        ext=external.get(dim,0.0); residual=final-initial-ext; tolerance=max(1e-12,abs(initial)*1e-10,abs(ext)*1e-10)
        conservation[dim]={"initial_total_base":initial,"final_total_base":final,"external_net_base":ext,"residual_base":residual}
        passed=passed and abs(residual)<=tolerance
    return NetworkResult(model_id,duration,data["time_unit"],inventory_results,flow_results,conservation,passed)
