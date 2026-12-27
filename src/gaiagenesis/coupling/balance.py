"""Elemental resource transfer accounting over a canonical state vector.

This module balances C, N, P and H2O inventories. It does not calculate biological
uptake, growth, photosynthesis, mineralization, transpiration or reaction kinetics.
"""
from __future__ import annotations
from dataclasses import asdict,dataclass
import math
from typing import Any
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.core.units import inventory_factor,rate_factor,time_factor
from gaiagenesis.state.vector import StateVector,validate_state_vector
from .fluxes import ResourceFlux,validate_resource_fluxes

@dataclass(frozen=True)
class CoupledBalanceResult:
    model_id:str
    state_id:str
    duration:float
    time_unit:str
    final_state:dict[str,Any]
    fluxes:list[dict[str,Any]]
    resource_balances:dict[str,dict[str,float]]
    conservation_passed:bool
    interpretation:str="ELEMENTAL_RESOURCE_TRANSFER_ACCOUNTING_ONLY_NOT_BIOLOGICAL_KINETICS"
    def to_dict(self)->dict[str,Any]: return asdict(self)

def run_coupled_balance(data:dict[str,Any],source_registry:dict|None=None)->CoupledBalanceResult:
    required={"model_id","duration","time_unit","state","fluxes"}
    if not isinstance(data,dict) or set(data)!=required:
        raise ModelInputError(f"Coupled balance input must contain exactly: {', '.join(sorted(required))}.")
    model_id=data["model_id"]
    if not isinstance(model_id,str) or not model_id.strip(): raise ModelInputError("model_id must be a non-empty string.")
    duration=data["duration"]
    if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<=0:
        raise ModelInputError("duration must be finite and greater than zero.")
    try: duration_seconds=float(duration)*time_factor(data["time_unit"])
    except (ValueError,TypeError) as exc: raise ModelInputError(f"Invalid time_unit: {exc}") from exc
    state=validate_state_vector(data["state"],source_registry)
    fluxes=validate_resource_fluxes(data["fluxes"],state,source_registry)
    pool_map={p.pool_id:p for p in state.pools}
    factor_map={p.pool_id:inventory_factor(p.unit)[1] for p in state.pools}
    quantities={p.pool_id:p.quantity*factor_map[p.pool_id] for p in state.pools}
    initial_by_resource={r:sum(p.quantity*factor_map[p.pool_id] for p in state.pools if p.resource_id==r) for r in sorted({p.resource_id for p in state.pools})}
    external={}
    flow_results=[]
    for flux in fluxes:
        rate_scale=rate_factor(flux.rate_unit,"kg")
        amount=flux.rate*rate_scale*duration_seconds
        if flux.source_pool is not None: quantities[flux.source_pool]-=amount
        if flux.destination_pool is not None: quantities[flux.destination_pool]+=amount
        if flux.source_pool is None or flux.destination_pool is None:
            sign=1.0 if flux.source_pool is None else -1.0
            external[flux.resource_id]=external.get(flux.resource_id,0.0)+sign*amount
        flow_results.append({"flux_id":flux.flux_id,"resource_id":flux.resource_id,"source_pool":flux.source_pool,
          "destination_pool":flux.destination_pool,"rate":flux.rate,"rate_unit":flux.rate_unit,
          "transferred_kg":amount,"evidence_class":flux.evidence_class,"source_id":flux.source_id,
          "process_id":flux.process_id,"direction":"SOURCE_TO_DESTINATION"})
    final_pools=[]
    for pool in state.pools:
        final=quantities[pool.pool_id]; tol=max(1e-12,abs(pool.quantity*factor_map[pool.pool_id])*1e-10)
        if final < -tol: raise ModelInputError(f"Fluxes overdraw pool {pool.pool_id}: final quantity {final/factor_map[pool.pool_id]:.12g} {pool.unit}.")
        if final<0: final=0.0
        final_pools.append({"pool_id":pool.pool_id,"resource_id":pool.resource_id,"quantity":final/factor_map[pool.pool_id],
          "unit":pool.unit,"quantity_kg":final,"evidence_class":pool.evidence_class,"source_id":pool.source_id})
    balances={}; passed=True
    for resource,initial in initial_by_resource.items():
        final=sum(p["quantity_kg"] for p in final_pools if p["resource_id"]==resource)
        ext=external.get(resource,0.0); residual=final-initial-ext; tol=max(1e-12,abs(initial)*1e-10,abs(ext)*1e-10)
        balances[resource]={"initial_total_kg":initial,"final_total_kg":final,"external_net_kg":ext,"residual_kg":residual}
        passed=passed and abs(residual)<=tol
    return CoupledBalanceResult(model_id,state.state_id,float(duration),data["time_unit"],
      {"state_id":state.state_id,"state_version":state.state_version,"pools":final_pools},
      flow_results,balances,passed)
