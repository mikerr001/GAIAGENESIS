"""Typed, positive-direction resource fluxes for the canonical state vector."""
from __future__ import annotations
from dataclasses import asdict,dataclass
import math
from typing import Any
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.units import rate_factor
from gaiagenesis.state.vector import EVIDENCE_CLASSES,RESOURCE_IDS,StateVector,_validate_evidence

@dataclass(frozen=True)
class ResourceFlux:
    flux_id:str
    resource_id:str
    source_pool:str|None
    destination_pool:str|None
    rate:float
    rate_unit:str
    evidence_class:str
    source_id:str|None=None
    process_id:str|None=None
    def to_dict(self)->dict[str,Any]: return asdict(self)

def validate_resource_fluxes(data:Any,state:StateVector,source_registry:dict|None=None)->tuple[ResourceFlux,...]:
    if not isinstance(data,list): raise ModelInputError("fluxes must be a list.")
    pools={p.pool_id:p for p in state.pools}; seen=set(); result=[]
    for i,item in enumerate(data):
        required={"flux_id","resource_id","source_pool","destination_pool","rate","rate_unit","evidence_class"}
        optional={"source_id","process_id"}
        if not isinstance(item,dict) or not required.issubset(item) or set(item)-required-optional:
            raise ModelInputError(f"fluxes[{i}] has invalid fields.")
        label=f"fluxes[{i}]"; fid=item["flux_id"]; resource=item["resource_id"]
        if not isinstance(fid,str) or not fid.strip() or fid in seen: raise ModelInputError(f"{label}.flux_id must be unique and non-empty.")
        seen.add(fid)
        if resource not in RESOURCE_IDS: raise ModelInputError(f"{label}.resource_id is not supported.")
        src,dst=item["source_pool"],item["destination_pool"]
        for field,endpoint in (("source_pool",src),("destination_pool",dst)):
            if endpoint is not None and (not isinstance(endpoint,str) or not endpoint.strip()):
                raise ModelInputError(f"{label}.{field} must be a known pool ID or null.")
            if endpoint is not None and endpoint not in pools: raise ModelInputError(f"{label} references unknown {field}: {endpoint!r}.")
        if src is None and dst is None: raise ModelInputError(f"{label} cannot have both endpoints external.")
        if src is not None and src==dst: raise ModelInputError(f"{label} cannot transfer a pool to itself.")
        for endpoint in (src,dst):
            if endpoint is not None and pools[endpoint].resource_id!=resource:
                raise ModelInputError(f"{label} resource {resource} does not match pool {endpoint} resource {pools[endpoint].resource_id}.")
        rate=item["rate"]
        if isinstance(rate,bool) or not isinstance(rate,(int,float)) or not math.isfinite(rate) or rate<0:
            raise ModelInputError(f"{label}.rate must be finite numeric and non-negative.")
        if not isinstance(item["rate_unit"],str): raise ModelInputError(f"{label}.rate_unit must be a string.")
        try: rate_factor(item["rate_unit"],"kg")
        except ValueError as exc: raise ModelInputError(f"{label}.rate_unit: {exc}") from exc
        process=item.get("process_id")
        if process is not None and (not isinstance(process,str) or not process.strip()): raise ModelInputError(f"{label}.process_id must be non-empty when supplied.")
        _validate_evidence(item["evidence_class"],item.get("source_id"),label,source_registry)
        result.append(ResourceFlux(fid,resource,src,dst,float(rate),item["rate_unit"],item["evidence_class"],item.get("source_id"),process))
    return tuple(result)
