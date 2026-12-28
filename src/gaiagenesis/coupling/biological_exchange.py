"""Evidence-tagged organism/process exchange accounting.

This layer does not invent growth rates, quotas, photosynthetic quotients or
crop demand. Every elemental transfer rate is supplied explicitly by the user
or a selected upstream model and is audited by the canonical balance engine.
"""
from __future__ import annotations

from copy import deepcopy
import math
from typing import Any

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.coupling.balance import run_coupled_balance
from gaiagenesis.core.units import time_factor
from gaiagenesis.timing.aggregation import integrate_rate_samples

_PROCESS_TYPES = {
    "algae_photosynthesis",
    "crop_photosynthesis",
    "respiration",
    "nutrient_uptake",
    "harvest",
    "biomass_transfer",
    "water_transfer",
    "gas_exchange",
    "other",
}


def run_biological_exchange(data: dict[str, Any], source_registry: dict | None = None) -> dict[str, Any]:
    """Apply declared organism-process fluxes and audit elemental conservation.

    Required top-level fields: model_id, duration, time_unit, state, processes.
    Each process identifies an organism/taxon, a process type and evidence
    class, then supplies explicit positive-direction elemental flux rates.
    """
    required = {"model_id", "duration", "time_unit", "state", "processes"}
    if not isinstance(data, dict) or set(data) - required - {"source_registry"} or not required.issubset(data):
        raise ModelInputError(
            "Biological exchange input must contain exactly: "
            + ", ".join(sorted(required))
            + "."
        )
    processes = data["processes"]
    if not isinstance(processes, list) or not processes:
        raise ModelInputError("processes must be a non-empty list.")
    process_ids: set[str] = set()
    flux_ids: set[str] = set()
    flattened: list[dict[str, Any]] = []
    process_records: list[dict[str, Any]] = []
    try:
        duration_seconds = float(data["duration"]) * time_factor(data["time_unit"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ModelInputError(f"Invalid biological exchange duration/time_unit: {exc}") from exc
    if not math.isfinite(duration_seconds) or duration_seconds <= 0:
        raise ModelInputError("Biological exchange duration must be finite and positive.")
    for index, process in enumerate(processes):
        required_process = {
            "process_id", "organism_id", "taxon", "process_type",
            "evidence_class", "fluxes",
        }
        optional_process = {"source_id", "model_id", "model_revision", "notes"}
        if not isinstance(process, dict) or not required_process.issubset(process) or set(process) - required_process - optional_process:
            raise ModelInputError(f"processes[{index}] has invalid fields.")
        pid = process["process_id"]
        if not isinstance(pid, str) or not pid.strip() or pid in process_ids:
            raise ModelInputError(f"processes[{index}].process_id must be unique and non-empty.")
        process_ids.add(pid)
        for field in ("organism_id", "taxon"):
            value = process[field]
            if not isinstance(value, str) or not value.strip():
                raise ModelInputError(f"processes[{index}].{field} must be non-empty.")
        if process["process_type"] not in _PROCESS_TYPES:
            raise ModelInputError(f"processes[{index}].process_type is unsupported.")
        if not isinstance(process["evidence_class"], str):
            raise ModelInputError(f"processes[{index}].evidence_class must be a string.")
        source_id = process.get("source_id")
        if source_id is not None and (not isinstance(source_id, str) or not source_id.strip()):
            raise ModelInputError(f"processes[{index}].source_id must be non-empty when supplied.")
        if process["evidence_class"] in {"MEASURED_PROJECT", "MEASURED_EXTERNAL", "LITERATURE_SUPPORTED"} and not source_id:
            raise ModelInputError(
                f"processes[{index}] requires source_id for evidence class {process['evidence_class']}."
            )
        fluxes = process["fluxes"]
        if not isinstance(fluxes, list) or not fluxes:
            raise ModelInputError(f"processes[{index}].fluxes must be a non-empty list.")
        flux_integrations = []
        for flux_index, flux in enumerate(fluxes):
            flux_base = {"flux_id", "resource_id", "source_pool", "destination_pool"}
            static_fields = flux_base | {"rate", "rate_unit"}
            sampled_fields = flux_base | {"rate_samples"}
            if not isinstance(flux, dict) or set(flux) not in (static_fields, sampled_fields):
                raise ModelInputError(
                    f"processes[{index}].fluxes[{flux_index}] must contain identity/endpoints and either rate/rate_unit or rate_samples."
                )
            fid = flux["flux_id"]
            if not isinstance(fid, str) or not fid.strip() or fid in flux_ids:
                raise ModelInputError("Biological exchange flux IDs must be globally unique and non-empty.")
            flux_ids.add(fid)
            if "rate_samples" in flux:
                integration = integrate_rate_samples(
                    flux["rate_samples"], start_time_s=0.0, end_time_s=duration_seconds
                )
                normalized_flux = {
                    key: deepcopy(value) for key, value in flux.items() if key != "rate_samples"
                }
                normalized_flux.update({
                    "rate": integration["average_rate_kg_per_s"],
                    "rate_unit": "kg/s",
                })
                flux_integrations.append({
                    "flux_id": fid,
                    "source_samples": deepcopy(flux["rate_samples"]),
                    "integration": integration,
                })
            else:
                normalized_flux = deepcopy(flux)
            flattened.append({
                **normalized_flux,
                "evidence_class": process["evidence_class"],
                "source_id": source_id,
                "process_id": pid,
            })
        process_records.append({
            "process_id": pid,
            "organism_id": process["organism_id"],
            "taxon": process["taxon"],
            "process_type": process["process_type"],
            "evidence_class": process["evidence_class"],
            "source_id": source_id,
            "model_id": process.get("model_id"),
            "model_revision": process.get("model_revision"),
            "notes": process.get("notes"),
            "flux_ids": [flux["flux_id"] for flux in fluxes],
            "flux_integrations": flux_integrations,
        })
    balance_input = {
        "model_id": data["model_id"],
        "duration": data["duration"],
        "time_unit": data["time_unit"],
        "state": deepcopy(data["state"]),
        "fluxes": flattened,
    }
    result = run_coupled_balance(balance_input, source_registry=source_registry if source_registry is not None else data.get("source_registry")).to_dict()
    return {
        "model_id": data["model_id"],
        "duration": data["duration"],
        "time_unit": data["time_unit"],
        "processes": process_records,
        "result": result,
        "conservation_passed": result["conservation_passed"],
        "maturity": "IMPLEMENTED",
        "execution_profile": "ACCOUNTING_ONLY",
        "evidence_status": "NOT_ASSESSED",
        "interpretation": "EXPLICIT_EVIDENCE_TAGGED_ORGANISM_PROCESS_EXCHANGE_ACCOUNTING_NOT_BIOLOGICAL_KINETICS",
        "limitations": [
            "All rates and elemental transfer mappings are explicit inputs; no growth, photosynthesis, respiration, uptake or crop-demand kinetics are inferred.",
            "The model does not derive stoichiometric coefficients from organism identity or taxon.",
            "A conservation pass verifies bookkeeping consistency only, not biological plausibility.",
            "Oxygen and carbon dioxide chemistry, carbonate speciation and gas-liquid transfer require separately justified process models.",
            "Organism-specific calibration and independent validation are not performed by this accounting layer.",
        ],
    }
