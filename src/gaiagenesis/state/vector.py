"""Canonical elemental resource state vector for coupled-system accounting."""
from __future__ import annotations
from dataclasses import asdict,dataclass
import math
from typing import Any
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.units import inventory_factor

RESOURCE_IDS={"C","N","P","H2O"}
EVIDENCE_CLASSES={"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}

@dataclass(frozen=True)
class ResourcePool:
    pool_id:str
    resource_id:str
    quantity:float
    unit:str
    evidence_class:str
    source_id:str|None=None
    def to_dict(self)->dict[str,Any]: return asdict(self)

@dataclass(frozen=True)
class StateVector:
    state_id:str
    state_version:str
    pools:tuple[ResourcePool,...]
    def to_dict(self)->dict[str,Any]:
        return {"state_id":self.state_id,"state_version":self.state_version,"pools":[p.to_dict() for p in self.pools]}

def _validate_evidence(evidence_class:Any,source_id:Any,label:str,source_registry:dict|None)->None:
    if not isinstance(evidence_class,str) or evidence_class not in EVIDENCE_CLASSES:
        raise ModelInputError(f"{label}.evidence_class is not a registered evidence class.")
    if source_id is not None and (not isinstance(source_id,str) or not source_id.strip()):
        raise ModelInputError(f"{label}.source_id must be a non-empty string when supplied.")
    if evidence_class in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED"} and not source_id:
        raise ModelInputError(f"{label} requires source_id for evidence class {evidence_class}.")
    if source_id:
        if source_registry is None: raise ModelInputError(f"{label} supplies source_id but no source_registry was provided.")
        from gaiagenesis.verification.evidence_registry import validate_source_registry
        try: records=validate_source_registry(source_registry)["records"]
        except Exception as exc: raise ModelInputError(f"Invalid source registry: {exc}") from exc
        if source_id not in {r["source_id"] for r in records}: raise ModelInputError(f"{label} references unknown source_id: {source_id}")

def validate_state_vector(data:Any,source_registry:dict|None=None)->StateVector:
    if not isinstance(data,dict) or set(data)!={"state_id","state_version","pools"}:
        raise ModelInputError("state vector must contain exactly state_id, state_version and pools.")
    if not isinstance(data["state_id"],str) or not data["state_id"].strip(): raise ModelInputError("state_id must be a non-empty string.")
    if not isinstance(data["state_version"],str) or not data["state_version"].strip(): raise ModelInputError("state_version must be a non-empty string.")
    if not isinstance(data["pools"],list) or not data["pools"]: raise ModelInputError("state vector pools must be a non-empty list.")
    pools=[]; seen=set()
    for i,item in enumerate(data["pools"]):
        required={"pool_id","resource_id","quantity","unit","evidence_class"}
        if not isinstance(item,dict) or set(item) not in (required,required|{"source_id"}):
            raise ModelInputError(f"pools[{i}] must contain pool_id, resource_id, quantity, unit, evidence_class and optional source_id.")
        label=f"pools[{i}]"; ident=item["pool_id"]; resource=item["resource_id"]
        if not isinstance(ident,str) or not ident.strip() or ident in seen: raise ModelInputError(f"{label}.pool_id must be unique and non-empty.")
        seen.add(ident)
        if resource not in RESOURCE_IDS: raise ModelInputError(f"{label}.resource_id must be one of {sorted(RESOURCE_IDS)}.")
        quantity=item["quantity"]
        if isinstance(quantity,bool) or not isinstance(quantity,(int,float)) or not math.isfinite(quantity) or quantity<0:
            raise ModelInputError(f"{label}.quantity must be finite and non-negative.")
        try: dimension,_=inventory_factor(item["unit"])
        except (ValueError,TypeError) as exc: raise ModelInputError(f"{label}.unit: {exc}") from exc
        if dimension!="mass": raise ModelInputError(f"{label}.unit must be a mass unit; {resource} inventories are element-mass pools.")
        _validate_evidence(item["evidence_class"],item.get("source_id"),label,source_registry)
        pools.append(ResourcePool(ident,resource,float(quantity),item["unit"],item["evidence_class"],item.get("source_id")))
    return StateVector(data["state_id"],data["state_version"],tuple(pools))
