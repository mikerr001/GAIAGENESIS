"""Stoichiometric reaction-extent accounting; no kinetics or biological claims."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import math
from typing import Any
from gaiagenesis.core.errors import ModelInputError

@dataclass(frozen=True)
class ReactionExtentResult:
    reaction_id: str
    evidence_class: str
    source_id: str | None
    extent_mol: float
    maximum_extent_mol: float
    limiting_reactants: list[str]
    initial_species: list[dict[str, Any]]
    final_species: list[dict[str, Any]]
    initial_mass_g: float
    final_mass_g: float
    mass_closure_residual_g: float
    stoichiometric_mass_residual_g_per_mol_extent: float
    stoichiometric_mass_tolerance_g_per_mol_extent: float
    stoichiometric_mass_balanced: bool
    mass_closure_tolerance_g: float
    mass_closure_passed: bool
    mass_balance_passed: bool
    interpretation: str = "STOICHIOMETRIC_ACCOUNTING_ONLY_NOT_A_KINETIC_OR_BIOLOGICAL_MODEL"
    def to_dict(self) -> dict[str, Any]: return asdict(self)

def _finite_number(value: Any, field: str) -> float:
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ModelInputError(f"{field} must be finite numeric data.")
    return float(value)

def calculate_reaction_extent(data: dict[str, Any], source_registry: dict[str, Any] | None = None) -> ReactionExtentResult:
    """Apply one non-negative extent to a closed species inventory; no rate law is inferred."""
    required={"reaction_id","evidence_class","extent_mol","species","stoichiometry","molar_mass_g_mol"}
    if not isinstance(data,dict) or set(data) not in (required,required|{"source_id"}):
        raise ModelInputError(f"Reaction input must contain: {', '.join(sorted(required))}, and optional source_id.")
    rid=data["reaction_id"]
    if not isinstance(rid,str) or not rid.strip(): raise ModelInputError("reaction_id must be a non-empty string.")
    evidence=data["evidence_class"]
    allowed={"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED","DERIVED","ESTIMATED","ASSUMED","HYPOTHESIS","SYNTHETIC","UNKNOWN"}
    if evidence not in allowed: raise ModelInputError("evidence_class must be a registered evidence class.")
    sid=data.get("source_id")
    if sid is not None and (not isinstance(sid,str) or not sid.strip()): raise ModelInputError("source_id must be a non-empty string when supplied.")
    if evidence in {"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED"} and not sid: raise ModelInputError(f"evidence_class {evidence} requires source_id.")
    if sid:
        if source_registry is None: raise ModelInputError("source_id was supplied but no source_registry was provided.")
        from gaiagenesis.verification.evidence_registry import validate_source_registry
        try: registry=validate_source_registry(source_registry)
        except Exception as exc: raise ModelInputError(f"Invalid source registry: {exc}") from exc
        if sid not in {r["source_id"] for r in registry["records"]}: raise ModelInputError(f"Unknown source_id: {sid}")
    extent=_finite_number(data["extent_mol"],"extent_mol")
    if extent<0: raise ModelInputError("extent_mol must be non-negative.")
    raw=data["species"]
    if not isinstance(raw,list) or not raw: raise ModelInputError("species must be a non-empty list.")
    amounts={}
    for i,item in enumerate(raw):
        if not isinstance(item,dict) or set(item)!={"species_id","initial_mol"}: raise ModelInputError(f"species[{i}] must contain exactly species_id and initial_mol.")
        ident=item["species_id"]
        if not isinstance(ident,str) or not ident.strip() or ident in amounts: raise ModelInputError(f"species[{i}].species_id must be unique and non-empty.")
        amount=_finite_number(item["initial_mol"],f"species[{i}].initial_mol")
        if amount<0: raise ModelInputError(f"species[{i}].initial_mol must be non-negative.")
        amounts[ident]=amount
    coeff=data["stoichiometry"]; masses=data["molar_mass_g_mol"]
    if not isinstance(coeff,dict) or set(coeff)!=set(amounts): raise ModelInputError("stoichiometry keys must match the declared species exactly.")
    if not isinstance(masses,dict) or set(masses)!=set(amounts): raise ModelInputError("molar_mass_g_mol keys must match the declared species exactly.")
    nu={}; mm={}
    for ident in amounts:
        nu[ident]=_finite_number(coeff[ident],f"stoichiometry.{ident}")
        if nu[ident]==0: raise ModelInputError(f"stoichiometry.{ident} must be non-zero.")
        mm[ident]=_finite_number(masses[ident],f"molar_mass_g_mol.{ident}")
        if mm[ident]<=0: raise ModelInputError(f"molar_mass_g_mol.{ident} must be greater than zero.")
    reactants=[k for k,v in nu.items() if v<0]
    if not reactants: raise ModelInputError("At least one reactant (negative stoichiometric coefficient) is required.")
    capacities={k:amounts[k]/-nu[k] for k in reactants}
    maximum=min(capacities.values()); limtol=max(1e-12,abs(maximum)*1e-12)
    limiting=[k for k,v in capacities.items() if abs(v-maximum)<=limtol]
    if extent>maximum+limtol: raise ModelInputError(f"Requested extent {extent:.12g} mol exceeds maximum feasible extent {maximum:.12g} mol (limiting: {', '.join(limiting)}).")
    final={}
    for k,initial in amounts.items():
        value=initial+nu[k]*extent; tol=max(1e-12,abs(initial)*1e-12)
        if value < -tol: raise ModelInputError(f"Reaction extent overdraws species {k}.")
        final[k]=0.0 if value<0 else value
    initial_mass=sum(amounts[k]*mm[k] for k in amounts)
    final_mass=sum(final[k]*mm[k] for k in amounts)
    stoich_residual=sum(nu[k]*mm[k] for k in amounts)
    mass_residual=final_mass-initial_mass
    mass_tol=max(1e-9,abs(initial_mass)*1e-10,abs(final_mass)*1e-10)
    stoich_tol=max(1e-9,sum(abs(nu[k]*mm[k]) for k in amounts)*1e-10)
    stoich_ok=abs(stoich_residual)<=stoich_tol
    closure_ok=abs(mass_residual)<=mass_tol
    def records(values):
        return [{"species_id":k,"amount_mol":values[k],"molar_mass_g_mol":mm[k],"mass_g":values[k]*mm[k],"stoichiometric_coefficient":nu[k]} for k in amounts]
    return ReactionExtentResult(rid,evidence,sid,extent,maximum,limiting,records(amounts),records(final),
        initial_mass,final_mass,mass_residual,stoich_residual,stoich_tol,stoich_ok,mass_tol,closure_ok,closure_ok and stoich_ok)
