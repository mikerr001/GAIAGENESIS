"""Deterministic project studies with reproducible model execution receipts."""
from __future__ import annotations

import hashlib
import json
import math
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from gaiagenesis.projects.design import geometry_report
from gaiagenesis.projects.validation import validate_project
from gaiagenesis.coupling.balance import run_coupled_balance
from gaiagenesis.coupling.biological_exchange import run_biological_exchange
from gaiagenesis.models.registry import get_model
from gaiagenesis.orchestrator.model_runner import run_registered_model
from gaiagenesis.verification.model_evaluation import evaluate_prediction_evidence, evaluate_validation_gate


def canonical_hash(value):
    """Hash JSON-compatible data using a stable canonical representation."""
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def preflight(project, scenario_id=None, selected_models=None):
    validate_project(project)
    revision = next(r for r in project["design_revisions"] if r["revision_id"] == project["current_design_revision"])
    scenario = next((s for s in project["scenarios"] if scenario_id is None or s["scenario_id"] == scenario_id), None)
    blockers = []
    warnings = [
        "This preview computes geometry and engineering graph integrity only.",
        "No biological growth, gas exchange kinetics, crop yield, thermal dynamics, CFD, FEA or life-support performance is simulated.",
    ]
    if scenario is None:
        blockers.append("No matching scenario exists.")
    if not revision["components"]:
        warnings.append("The current design contains no components.")
    for component in revision["components"]:
        geometry = component.get("geometry", {})
        shape = geometry.get("shape")
        if not geometry:
            warnings.append(f"Component {component['component_id']} has no geometry.")
            continue
        required = ("length_m", "width_m", "height_m") if shape in ("rectangular", "box") else ("diameter_m", "height_m") if shape == "cylindrical" else None
        if required is None:
            blockers.append(f"Component {component['component_id']} uses unsupported geometry shape {shape!r}.")
            continue
        for key in required:
            value = geometry.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                blockers.append(f"Component {component['component_id']} requires a finite positive {key} in metres.")
    if selected_models is not None:
        if not isinstance(selected_models, list):
            blockers.append("selected_models must be an array.")
        else:
            seen = set()
            for item in selected_models:
                if not isinstance(item, dict) or set(item) - {"model_id", "params", "context", "timeout_seconds"} or "model_id" not in item:
                    blockers.append("Each selected model requires model_id and may contain params, context and timeout_seconds only.")
                    continue
                model_id = item["model_id"]
                if not isinstance(model_id, str) or model_id in seen:
                    blockers.append(f"Selected model ID is invalid or duplicated: {model_id!r}.")
                    continue
                seen.add(model_id)
                try:
                    descriptor = get_model(model_id)
                    if not descriptor.get("adapter_path"):
                        blockers.append(f"Model {model_id} has no executable adapter.")
                    if not isinstance(item.get("params", {}), dict) or not isinstance(item.get("context", {}), dict):
                        blockers.append(f"Model {model_id} params and context must be objects.")
                    timeout = item.get("timeout_seconds", 120)
                    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0 or timeout > 600:
                        blockers.append(f"Model {model_id} timeout_seconds must be finite and between 0 and 600.")
                except KeyError:
                    blockers.append(f"Unknown registered model: {model_id}.")
    return {
        "ready": not blockers,
        "blockers": blockers,
        "warnings": warnings,
        "design_revision_id": revision["revision_id"],
        "scenario_id": scenario["scenario_id"] if scenario else None,
        "design_hash": canonical_hash(revision),
        "scenario_hash": canonical_hash(scenario) if scenario else None,
        "selected_model_ids": [item["model_id"] for item in (selected_models or []) if isinstance(item, dict) and isinstance(item.get("model_id"), str)],
    }


def _execute_selected_models(selected_models, study_run_id, repository_root=None):
    """Execute selected registered adapters and retain exact request/result provenance."""
    executions = []
    for index, selection in enumerate(selected_models or []):
        model_id = selection["model_id"]
        descriptor = get_model(model_id)
        request = {
            "contract_version": "1.0.0",
            "run_id": f"{study_run_id}-{index:02d}-{model_id.lower().replace('/', '-')}",
            "params": deepcopy(selection.get("params", {})),
        }
        if selection.get("context") is not None:
            request["context"] = deepcopy(selection["context"])
        request_hash = canonical_hash(request)
        record = {
            "model_id": model_id,
            "display_name": descriptor["display_name"],
            "engine": descriptor["engine"],
            "source_repository": descriptor.get("source_repository"),
            "source_revision": descriptor.get("source_revision"),
            "source_license": descriptor.get("source_license"),
            "adapter_path": descriptor["adapter_path"],
            "maturity": descriptor["maturity"],
            "execution_profile": descriptor["execution_profile"],
            "canonical_mapping": descriptor["canonical_mapping"],
            "limitations": list(descriptor["limitations"]),
            "request": request,
            "request_sha256": request_hash,
            "status": "failed",
            "evidence_status": "NOT_ASSESSED",
        }
        try:
            result = run_registered_model(
                model_id,
                request,
                timeout_seconds=float(selection.get("timeout_seconds", 120)),
                repository_root=repository_root,
            )
            record["result"] = result
            record["result_sha256"] = canonical_hash(result)
            record["status"] = result["status"]
        except Exception as exc:
            record["error"] = f"{type(exc).__name__}: {exc}"
            record["status"] = "failed"
        executions.append(record)
    return executions


def execute_design_study(
    project,
    output_root,
    scenario_id=None,
    coupled_balance_input=None,
    selected_models=None,
    repository_root=None,
    biological_exchange_input=None,
    validation_evidence_input=None,
    validation_criteria=None,
    validation_reviewer_decision="PENDING",
):
    check = preflight(project, scenario_id, selected_models)
    if not check["ready"]:
        raise ValueError("Study preflight blocked: " + "; ".join(check["blockers"]))
    design_snapshot = next(r for r in project["design_revisions"] if r["revision_id"] == check["design_revision_id"])
    scenario_snapshot = next(s for s in project["scenarios"] if s["scenario_id"] == check["scenario_id"])
    study_run_id = "run-" + uuid4().hex[:12]
    receipt = {
        "run_id": study_run_id,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z"),
        "project_id": project["project_id"],
        "design_revision_id": check["design_revision_id"],
        "scenario_id": check["scenario_id"],
        "design_hash": check["design_hash"],
        "scenario_hash": check["scenario_hash"],
        "design_snapshot": deepcopy(design_snapshot),
        "scenario_snapshot": deepcopy(scenario_snapshot),
        "software_version": "0.4.0.dev0",
        "study_type": "engineering_geometry_and_graph_inspection",
        "maturity": "IMPLEMENTED",
        "preflight": check,
        "results": geometry_report(project),
        "limitations": [
            "Component envelope volume is not internal usable volume.",
            "Summed component volumes are not system free volume or packing.",
            "Connections represent typed topology, not solved flow or pressure.",
            "This is not a calibrated or validated engineering model.",
        ],
    }
    if coupled_balance_input is not None:
        balance_result = run_coupled_balance(coupled_balance_input).to_dict()
        receipt["resource_accounting"] = {
            "input_hash": canonical_hash(coupled_balance_input),
            "input": deepcopy(coupled_balance_input),
            "result": balance_result,
            "maturity": "IMPLEMENTED",
            "interpretation": "ELEMENTAL_INVENTORY_TRANSFER_ACCOUNTING_ONLY_NOT_BIOLOGICAL_KINETICS",
        }
        receipt["study_type"] = "engineering_geometry_graph_and_resource_accounting"
        receipt["limitations"].append(
            "Resource ledger applies user-specified constant fluxes; it does not calculate biological rates, growth, photosynthesis, nutrient uptake or gas-transfer kinetics."
        )
    if biological_exchange_input is not None:
        biological_result = run_biological_exchange(biological_exchange_input).copy()
        receipt["biological_exchange"] = {
            "input_hash": canonical_hash(biological_exchange_input),
            "input": deepcopy(biological_exchange_input),
            "result": biological_result,
            "result_hash": canonical_hash(biological_result),
            "maturity": "IMPLEMENTED",
            "execution_profile": "ACCOUNTING_ONLY",
            "evidence_status": "NOT_ASSESSED",
        }
        receipt["study_type"] += "_with_biological_exchange"
        receipt["limitations"].extend(biological_result["limitations"])
    if validation_evidence_input is not None:
        evaluation = evaluate_prediction_evidence(validation_evidence_input)
        evidence_record = {
            "input_hash": canonical_hash(validation_evidence_input),
            "input": deepcopy(validation_evidence_input),
            "evaluation": evaluation,
            "evaluation_hash": canonical_hash(evaluation),
        }
        if validation_criteria is not None:
            gate = evaluate_validation_gate(evaluation, validation_criteria, validation_reviewer_decision)
            evidence_record["validation_gate"] = gate
            evidence_record["criteria_hash"] = canonical_hash(validation_criteria)
        receipt["model_evaluation"] = evidence_record
        receipt["limitations"].extend(evaluation["limitations"])
        receipt["study_type"] += "_with_model_evidence_evaluation"
    if selected_models:
        receipt["model_runs"] = _execute_selected_models(selected_models, study_run_id, repository_root)
        receipt["study_type"] += "_with_registered_models"
        if any(item["status"] != "success" for item in receipt["model_runs"]):
            receipt["execution_status"] = "partial_or_failed"
        else:
            receipt["execution_status"] = "success"
        receipt["limitations"].append(
            "Registered model outputs retain native semantics; no cross-model coupling or canonical resource flux is inferred unless a separately audited mapping is explicitly enabled."
        )
    receipt["receipt_sha256"] = canonical_hash(receipt)
    directory = Path(output_root) / project["project_id"] / "runs"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (receipt["run_id"] + ".json")
    path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"receipt": receipt, "path": str(path)}
