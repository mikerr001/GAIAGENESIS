"""Strict envelope validation for isolated upstream-tool adapters.

This module validates the transport envelope only. Tool-specific scientific
parameters and outputs require separate, versioned schemas.
"""
from __future__ import annotations

from typing import Any

CONTRACT_VERSION = "1.0.0"
REQUEST_KEYS = {"contract_version", "run_id", "params", "context"}
RESULT_KEYS = {"contract_version", "run_id", "status", "result", "diagnostics", "provenance"}
RESULT_STATUSES = {"success", "partial", "failed", "not_run"}
UPSTREAM_STATES = {"admitted", "pending_admission", "reference_only", "not_applicable"}


class ContractError(ValueError):
    """Raised when an adapter envelope violates the public contract."""


def validate_request(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ContractError("request must be an object")
    unknown = set(value) - REQUEST_KEYS
    missing = {"contract_version", "run_id", "params"} - set(value)
    if unknown or missing:
        raise ContractError(f"request keys invalid; missing={sorted(missing)}, unknown={sorted(unknown)}")
    if value["contract_version"] != CONTRACT_VERSION:
        raise ContractError(f"unsupported contract_version: {value['contract_version']!r}")
    if not isinstance(value["run_id"], str) or not value["run_id"].strip():
        raise ContractError("run_id must be a non-empty string")
    if not isinstance(value["params"], dict):
        raise ContractError("params must be an object")
    if "context" in value and not isinstance(value["context"], dict):
        raise ContractError("context must be an object when supplied")
    return value


def validate_result(value: Any, *, expected_run_id: str | None = None) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ContractError("result must be an object")
    unknown = set(value) - RESULT_KEYS
    missing = RESULT_KEYS - set(value)
    if unknown or missing:
        raise ContractError(f"result keys invalid; missing={sorted(missing)}, unknown={sorted(unknown)}")
    if value["contract_version"] != CONTRACT_VERSION:
        raise ContractError(f"unsupported contract_version: {value['contract_version']!r}")
    if not isinstance(value["run_id"], str) or not value["run_id"].strip():
        raise ContractError("run_id must be a non-empty string")
    if expected_run_id is not None and value["run_id"] != expected_run_id:
        raise ContractError("result run_id does not match request run_id")
    if value["status"] not in RESULT_STATUSES:
        raise ContractError(f"invalid result status: {value['status']!r}")
    if not isinstance(value["result"], dict):
        raise ContractError("result payload must be an object")
    if not isinstance(value["diagnostics"], list) or not all(isinstance(x, dict) for x in value["diagnostics"]):
        raise ContractError("diagnostics must be a list of objects")
    provenance = value["provenance"]
    if not isinstance(provenance, dict):
        raise ContractError("provenance must be an object")
    for key in ("adapter_id", "adapter_version", "upstream_status"):
        if key not in provenance:
            raise ContractError(f"provenance.{key} is required")
    if provenance["upstream_status"] not in UPSTREAM_STATES:
        raise ContractError("invalid provenance.upstream_status")
    if not isinstance(provenance["adapter_id"], str) or not provenance["adapter_id"].strip():
        raise ContractError("provenance.adapter_id must be non-empty")
    if not isinstance(provenance["adapter_version"], str) or not provenance["adapter_version"].strip():
        raise ContractError("provenance.adapter_version must be non-empty")
    return value
