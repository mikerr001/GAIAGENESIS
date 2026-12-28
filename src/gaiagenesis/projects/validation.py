"""Structural and cross-reference validation for project packages."""

from __future__ import annotations

import json
from datetime import datetime
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


class ProjectValidationError(ValueError):
    """Raised when a project package fails schema or integrity validation."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = tuple(errors)
        super().__init__("Project validation failed: " + "; ".join(errors))


def _schema() -> dict[str, Any]:
    schema_path = files("gaiagenesis.schemas").joinpath("project.schema.json")
    return json.loads(schema_path.read_text(encoding="utf-8"))


def validate_project(project: dict[str, Any]) -> None:
    """Validate schema constraints and references; raise with all detected errors.

    This validates document integrity only. It does not assess physical feasibility,
    model applicability, calibration or scientific validity.
    """
    validator = Draft202012Validator(_schema(), format_checker=FormatChecker())
    errors = [
        f"schema at {list(error.absolute_path)}: {error.message}"
        for error in validator.iter_errors(project)
    ]
    if errors:
        raise ProjectValidationError(errors)

    timestamp_paths = [("created_at",), ("updated_at",)]
    timestamp_paths.extend(
        ("design_revisions", index, "created_at")
        for index in range(len(project["design_revisions"]))
    )
    for path in timestamp_paths:
        value: Any = project
        for part in path:
            value = value[part]
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                raise ValueError("timezone offset is required")
        except (TypeError, ValueError) as exc:
            errors.append(f"timestamp at {list(path)} must be a valid timezone-aware ISO-8601 datetime: {exc}")

    if errors:
        raise ProjectValidationError(errors)

    def unique_ids(items: list[dict[str, Any]], key: str, label: str) -> set[str]:
        values = [item[key] for item in items]
        duplicates = sorted({value for value in values if values.count(value) > 1})
        if duplicates:
            errors.append(f"duplicate {label} IDs: {', '.join(duplicates)}")
        return set(values)

    unique_ids(project["requirements"], "requirement_id", "requirement")
    revision_ids = unique_ids(project["design_revisions"], "revision_id", "revision")
    scenario_ids = unique_ids(project["scenarios"], "scenario_id", "scenario")
    unique_ids(project["studies"], "study_id", "study")
    dataset_ids = unique_ids(project["datasets"], "dataset_id", "dataset")
    evidence_ids = unique_ids(project["evidence"], "evidence_id", "evidence")

    if project["current_design_revision"] not in revision_ids:
        errors.append("current_design_revision does not reference an existing revision")

    component_ids: set[str] = set()
    connection_ids: set[str] = set()
    for revision in project["design_revisions"]:
        components = revision["components"]
        current_components = unique_ids(components, "component_id", "component")
        # Component IDs may be reused across immutable revisions to represent the
        # same logical component; uniqueness is enforced within each snapshot.
        component_ids.update(current_components)
        local_ports: dict[tuple[str, str], dict[str, Any]] = {}
        for component in components:
            for port in component["ports"]:
                key = (component["component_id"], port["port_id"])
                if key in local_ports:
                    errors.append(f"duplicate port ID {port['port_id']} on {component['component_id']}")
                local_ports[key] = port
        local_connection_ids = unique_ids(revision["connections"], "connection_id", "connection")
        if connection_ids.intersection(local_connection_ids):
            errors.append("connection IDs must be unique across the project")
        connection_ids.update(local_connection_ids)
        for connection in revision["connections"]:
            source = (connection["source_component_id"], connection["source_port_id"])
            target = (connection["target_component_id"], connection["target_port_id"])
            source_port = local_ports.get(source)
            target_port = local_ports.get(target)
            if source_port is None:
                errors.append(f"connection {connection['connection_id']} has unresolved source port")
            if target_port is None:
                errors.append(f"connection {connection['connection_id']} has unresolved target port")
            if source_port is not None:
                if source_port["direction"] not in ("out", "bidirectional"):
                    errors.append(f"connection {connection['connection_id']} source port is not an output")
                if source_port["domain"] != connection["domain"]:
                    errors.append(f"connection {connection['connection_id']} source domain mismatch")
                if source_port["medium"] != connection["medium"]:
                    errors.append(f"connection {connection['connection_id']} source medium mismatch")
            if target_port is not None:
                if target_port["direction"] not in ("in", "bidirectional"):
                    errors.append(f"connection {connection['connection_id']} target port is not an input")
                if target_port["domain"] != connection["domain"]:
                    errors.append(f"connection {connection['connection_id']} target domain mismatch")
                if target_port["medium"] != connection["medium"]:
                    errors.append(f"connection {connection['connection_id']} target medium mismatch")
            if source_port is not None and target_port is not None:
                if source_port["domain"] != target_port["domain"] or source_port["medium"] != target_port["medium"]:
                    errors.append(f"connection {connection['connection_id']} connects incompatible ports")

        parent = revision.get("parent_revision_id")
        if parent and parent not in revision_ids:
            errors.append(f"revision {revision['revision_id']} has unresolved parent {parent}")
        if parent == revision["revision_id"]:
            errors.append(f"revision {revision['revision_id']} cannot parent itself")

    parent_by_revision = {
        revision["revision_id"]: revision.get("parent_revision_id")
        for revision in project["design_revisions"]
    }
    for revision_id in parent_by_revision:
        visited: set[str] = set()
        cursor: str | None = revision_id
        while cursor is not None and cursor in parent_by_revision:
            if cursor in visited:
                errors.append(f"revision ancestry contains a cycle at {cursor}")
                break
            visited.add(cursor)
            cursor = parent_by_revision[cursor]

    for scenario in project["scenarios"]:
        for dataset_id in scenario.get("dataset_refs", []):
            if dataset_id not in dataset_ids:
                errors.append(f"scenario {scenario['scenario_id']} references missing dataset {dataset_id}")

    for study in project["studies"]:
        if study["design_revision_id"] not in revision_ids:
            errors.append(f"study {study['study_id']} references missing design revision")
        if study["scenario_id"] not in scenario_ids:
            errors.append(f"study {study['study_id']} references missing scenario")

    for requirement in project["requirements"]:
        for source_id in requirement.get("source_refs", []):
            if source_id not in evidence_ids and source_id not in dataset_ids:
                errors.append(f"requirement {requirement['requirement_id']} references missing source {source_id}")
        for component_id in requirement.get("allocated_to", []):
            if component_id not in component_ids:
                errors.append(f"requirement {requirement['requirement_id']} references missing component {component_id}")

    if errors:
        raise ProjectValidationError(errors)
