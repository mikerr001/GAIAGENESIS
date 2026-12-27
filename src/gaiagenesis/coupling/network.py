"""Conservative multi-inventory flow accounting (not a physical process solver)."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import math, re
from typing import Any
from ..core.errors import ModelInputError
from ..core.units import inventory_factor, time_factor
_RATE_RE = re.compile(r"^([A-Za-z0-9]+)/(s|min|h|day)$")
@dataclass(frozen=True)
class NetworkResult:
    model_id: str
    duration: float
    time_unit: str
    inventories: list[dict[str, Any]]
    flows: list[dict[str, Any]]
    conservation_by_dimension: dict[str, dict[str, float]]
    conservation_passed: bool
    interpretation: str = "GENERIC_ACCOUNTING_ONLY_NOT_A_PHYSICAL_PROCESS_MODEL"
    def to_dict(self) -> dict[str, Any]: return asdict(self)
def _finite_nonnegative(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value): raise ModelInputError(f"{field} must be finite numeric data.")
    if value < 0: raise ModelInputError(f"{field} must be non-negative.")
    return float(value)
def run_inventory_network(data: dict[str, Any], source_registry: dict[str, Any] | None = None) -> NetworkResult:
    """Apply constant-rate transfers; external flows are explicit and accounted."""
    allowed = {"model_id", "duration", "time_unit", "inventories", "flows"}
    if not isinstance(data, dict) or set(data) != allowed: raise ModelInputError(f"Network input must contain exactly: {', '.join(sorted(allowed))}.")
    model_id = data["model_id"]
    if not isinstance(model_id, str) or not model_id.strip(): raise ModelInputError("model_id must be a non-empty string.")
    duration = _finite_nonnegative(data["duration"], "duration")
    if duration <= 0: raise ModelInputError("duration must be greater than zero.")
    try: seconds = duration * time_factor(data["time_unit"])
    except (KeyError, ValueError, TypeError) as exc: raise ModelInputError(f"Invalid time_unit: {data.get('time_unit')!r}") from exc
    available_sources = None
    if source_registry is not None:
        from gaiagenesis.verification.evidence_registry import validate_source_registry
        try: available_sources = {r["source_id"] for r in validate_source_registry(source_registry)["records"]}
        except Exception as exc: raise ModelInputError(f"Invalid source registry: {exc}") from exc
    classes = {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}
    def check_evidence(record: dict, label: str) -> None:
        cls = record.get("evidence_class"); sid = record.get("source_id")
        if cls not in classes: raise ModelInputError(f"{label}.evidence_class must be one of the registered evidence classes.")
        if sid is not None and (not isinstance(sid,str) or not sid.strip()): raise ModelInputError(f"{label}.source_id must be non-empty when supplied.")
        if cls in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED"} and not sid: raise ModelInputError(f"{label} requires source_id for evidence class {cls}.")
        if sid and (available_sources is None or sid not in available_sources): raise ModelInputError(f"{label} references a source_id not present in source_registry.")
    if not isinstance(data["inventories"],list) or not data["inventories"]: raise ModelInputError("inventories must be a non-empty list.")
    states, base = {}, {}
    for i,item in enumerate(data["inventories"]):
        keys={"inventory_id","initial_quantity","unit","evidence_class"}
        if not isinstance(item,dict) or set(item) not in (keys,keys|{"source_id"}): raise ModelInputError(f"inventories[{i}] has invalid fields.")
        check_evidence(item,f"inventories[{i}]")
        ident=item["inventory_id"]
        if not isinstance(ident,str) or not ident.strip() or ident in states: raise ModelInputError(f"inventories[{i}].inventory_id must be unique and non-empty.")
        q=_finite_nonnegative(item["initial_quantity"],f"inventories[{i}].initial_quantity")
        try: dim,factor=inventory_factor(item["unit"])
        except (ValueError,TypeError) as exc: raise ModelInputError(str(exc)) from exc
        states[ident]={"unit":item["unit"],"dimension":dim,"factor":factor,"initial":q,"evidence_class":item["evidence_class"],"source_id":item.get("source_id")}
        base[ident]=q*factor
    if not isinstance(data["flows"],list): raise ModelInputError("flows must be a list.")
    seen, flow_results, external = set(), [], {}
    for i,f in enumerate(data["flows"]):
        required={"flow_id","source_inventory","destination_inventory","rate","rate_unit","evidence_class"}
        if not isinstance(f,dict) or set(f) not in (required,required|{"source_id"}): raise ModelInputError(f"flows[{i}] has invalid fields.")
        check_evidence(f,f"flows[{i}]")
        fid=f["flow_id"]
        if not isinstance(fid,str) or not fid.strip() or fid in seen: raise ModelInputError(f"flows[{i}].flow_id must be unique and non-empty.")
        seen.add(fid); src,dst=f["source_inventory"],f["destination_inventory"]
        if src is None and dst is None or src is not None and src not in states or dst is not None and dst not in states or src is not None and src==dst:
            raise ModelInputError(f"Flow {fid} has invalid endpoints.")
        rate=_finite_nonnegative(f["rate"],f"flows[{i}].rate")
        m=_RATE_RE.fullmatch(f["rate_unit"]) if isinstance(f["rate_unit"],str) else None
        if not m: raise ModelInputError(f"Flow {fid} rate_unit must have form '<unit>/<time-unit>'.")
        try: dim,factor=inventory_factor(m.group(1)); tscale=time_factor(m.group(2))
        except ValueError as exc: raise ModelInputError(str(exc)) from exc
        for endpoint in (src,dst):
            if endpoint is not None and states[endpoint]["dimension"] != dim: raise ModelInputError(f"Flow {fid} is dimensionally incompatible with inventory {endpoint}.")
        qty=rate*factor*seconds/tscale
        if src is not None: base[src]-=qty
        if dst is not None: base[dst]+=qty
        if src is None or dst is None:
            dim_name=states[dst if src is None else src]["dimension"]
            external[dim_name]=external.get(dim_name,0.0)+(qty if src is None else -qty)
        flow_results.append({"flow_id":fid,"source_inventory":src,"destination_inventory":dst,"rate":rate,"rate_unit":f["rate_unit"],"transferred_base_quantity":qty,"evidence_class":f["evidence_class"],"source_id":f.get("source_id"),"flow_type":"INTERNAL" if src is not None and dst is not None else ("EXTERNAL_INPUT" if src is None else "EXTERNAL_OUTPUT")})
    inv_results=[]
    for ident,s in states.items():
        final=base[ident]; tol=max(1e-12,abs(s["initial"]*s["factor"])*1e-12)
        if final < -tol: raise ModelInputError(f"Network overdraws inventory {ident}: final quantity {final/s['factor']:.12g} {s['unit']}.")
        if final<0: final=0.0
        inv_results.append({"inventory_id":ident,"initial_quantity":s["initial"],"final_quantity":final/s["factor"],"unit":s["unit"],"initial_base_quantity":s["initial"]*s["factor"],"final_base_quantity":final,"evidence_class":s["evidence_class"],"source_id":s["source_id"]})
    conservation={}; passed=True
    for dim in sorted({s["dimension"] for s in states.values()}):
        initial=sum(s["initial"]*s["factor"] for s in states.values() if s["dimension"]==dim)
        final=sum(r["final_base_quantity"] for r in inv_results if states[r["inventory_id"]]["dimension"]==dim)
        ext=external.get(dim,0.0); residual=final-initial-ext; tol=max(1e-12,abs(initial)*1e-10,abs(ext)*1e-10)
        conservation[dim]={"initial_total_base":initial,"final_total_base":final,"external_net_base":ext,"residual_base":residual}
        passed=passed and abs(residual)<=tol
    return NetworkResult(model_id,duration,data["time_unit"],inv_results,flow_results,conservation,passed)
