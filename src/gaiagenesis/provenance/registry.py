"""Compatibility exports; canonical evidence validation lives in verification."""
from gaiagenesis.verification.evidence_registry import SCHEMA_PATH, read_source_registry, validate_source_registry
__all__ = ["SCHEMA_PATH", "read_source_registry", "validate_source_registry"]
