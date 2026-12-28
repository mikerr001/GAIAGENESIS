"""Structural and semantic scenario validation."""
from __future__ import annotations
import json, math
from pathlib import Path
from jsonschema import Draft202012Validator
from gaiagenesis.core.errors import ScenarioValidationError
SCHEMA_PATH=Path(__file__).resolve().parents[1]/"schemas"/"scenario.schema.json"
ALLOWED_FAMILIES={"UNDERWATER","KENYAN_ASAL"}
def load_schema() -> dict:
    try: return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ScenarioValidationError(f"Unable to load scenario schema: {exc}") from exc
def validate_scenario(data: object, source_registry: dict|None=None) -> dict:
    if not isinstance(data,dict): raise ScenarioValidationError("Scenario root must be a JSON object.")
    errors=sorted(Draft202012Validator(load_schema()).iter_errors(data),key=lambda e:list(map(str,e.path)))
    if errors: raise ScenarioValidationError("; ".join(f"{'.'.join(map(str,e.path)) or '<root>'}: {e.message}" for e in errors))
    if data["scenario_family"] not in ALLOWED_FAMILIES: raise ScenarioValidationError("Unsupported scenario_family.")
    if not data["boundary_conditions"]: raise ScenarioValidationError("At least one boundary condition is required.")
    seen=set()
    for b in data["boundary_conditions"]:
        if b["parameter_id"] in seen: raise ScenarioValidationError(f"Duplicate boundary parameter_id: {b['parameter_id']}")
        seen.add(b["parameter_id"])
        if not math.isfinite(b["value"]): raise ScenarioValidationError(f"boundary_conditions[{b['parameter_id']}].value must be finite.")
    for key,value in data["initial_state"].items():
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value): raise ScenarioValidationError(f"initial_state.{key} must be finite numeric data.")
    if source_registry is not None:
        from gaiagenesis.provenance.registry import validate_source_registry
        ids={r["source_id"] for r in validate_source_registry(source_registry)["records"]}
        for b in data["boundary_conditions"]: _source_ref(b.get("source_id"),b["evidence_class"],b["parameter_id"],ids)
        inv=data["reference_inventory"]; _source_ref(inv.get("source_id"),inv["evidence_class"],"reference_inventory",ids)
    return data
def _source_ref(source_id,evidence_class,field,ids):
    required={"MEASURED_PROJECT","MEASURED_EXTERNAL","LITERATURE_SUPPORTED"}
    if evidence_class in required and not source_id: raise ScenarioValidationError(f"{field} requires source_id for evidence class {evidence_class}.")
    if source_id is not None and source_id not in ids: raise ScenarioValidationError(f"{field} references unknown source_id: {source_id}")
def read_scenario(path: str|Path,source_registry: dict|None=None) -> dict:
    try: data=json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ScenarioValidationError(f"Unable to read scenario JSON: {exc}") from exc
    return validate_scenario(data,source_registry=source_registry)
