import json
from importlib.resources import files

import pytest
from jsonschema import Draft202012Validator, FormatChecker


def _schema():
    path = files("gaiagenesis.schemas").joinpath("project.schema.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _minimal_project():
    return {
        "schema_version": "1.0.0",
        "project_id": "kelp-lab-alpha",
        "name": "Enclosed Agriculture Concept",
        "description": "Initial project definition; no feasibility claim.",
        "created_at": "2026-12-29T08:00:00Z",
        "updated_at": "2026-12-29T08:00:00Z",
        "status": "draft",
        "current_design_revision": "design-r0001",
        "requirements": [],
        "design_revisions": [
            {
                "revision_id": "design-r0001",
                "created_at": "2026-12-29T08:00:00Z",
                "label": "Initial concept",
                "components": [],
                "connections": [],
                "maturity": "concept",
            }
        ],
        "scenarios": [],
        "studies": [],
        "datasets": [],
        "evidence": [],
    }


def test_project_schema_is_valid_draft_2020_12():
    schema = _schema()
    Draft202012Validator.check_schema(schema)


def test_minimal_project_package_validates():
    validator = Draft202012Validator(_schema(), format_checker=FormatChecker())
    errors = list(validator.iter_errors(_minimal_project()))
    assert errors == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("schema_version", "0.9.0"),
        ("status", "running"),
        ("current_design_revision", ""),
        ("created_at", "not-a-timestamp"),
    ],
)
def test_project_schema_rejects_invalid_core_fields(field, value):
    project = _minimal_project()
    project[field] = value
    validator = Draft202012Validator(_schema(), format_checker=FormatChecker())
    assert list(validator.iter_errors(project))


def test_project_schema_rejects_unknown_top_level_fields():
    project = _minimal_project()
    project["unreviewed_physics_assumption"] = 42
    validator = Draft202012Validator(_schema(), format_checker=FormatChecker())
    assert list(validator.iter_errors(project))


def test_project_schema_allows_namespaced_extensions():
    project = _minimal_project()
    project["extensions"] = {"org.example.plugin": {"custom_value": 42}}
    validator = Draft202012Validator(_schema(), format_checker=FormatChecker())
    assert list(validator.iter_errors(project)) == []
