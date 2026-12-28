"""Validation helpers for the project's evidence source registry."""
from __future__ import annotations
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from gaiagenesis.core.errors import ScenarioValidationError
SCHEMA_PATH=Path(__file__).resolve().parents[1]/"schemas"/"source-registry.schema.json"
def validate_source_registry(data: object) -> dict:
    if not isinstance(data,dict): raise ScenarioValidationError("Source registry root must be a JSON object.")
    schema=json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors=sorted(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(data),key=lambda e:list(map(str,e.path)))
    if errors: raise ScenarioValidationError("; ".join(f"{'.'.join(map(str,e.path)) or '<root>'}: {e.message}" for e in errors))
    seen=set()
    for record in data["records"]:
        sid=record["source_id"]
        if sid in seen: raise ScenarioValidationError(f"Duplicate source_id: {sid}")
        seen.add(sid)
    return data
def read_source_registry(path: str|Path) -> dict:
    try: data=json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ScenarioValidationError(f"Unable to read source registry: {exc}") from exc
    return validate_source_registry(data)
