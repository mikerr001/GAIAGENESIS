"""Versioned external-tool adapter contracts owned by GAIAGENESIS core."""
from .contracts import CONTRACT_VERSION, ContractError, validate_request, validate_result
from .process import AdapterExecutionError, ProcessAdapter

__all__ = [
    "CONTRACT_VERSION", "ContractError", "validate_request", "validate_result",
    "AdapterExecutionError", "ProcessAdapter",
]
