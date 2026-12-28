import json

import pytest

from gaiagenesis.projects import ProjectStore, ProjectValidationError, validate_project


def minimal_project():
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
        "design_revisions": [{
            "revision_id": "design-r0001",
            "created_at": "2026-12-29T08:00:00Z",
            "label": "Initial concept",
            "components": [],
            "connections": [],
            "maturity": "concept",
        }],
        "scenarios": [],
        "studies": [],
        "datasets": [],
        "evidence": [],
    }


def test_project_store_create_load_round_trip(tmp_path):
    store = ProjectStore(tmp_path)
    project = minimal_project()
    digest = store.create(project)
    assert len(digest) == 64
    assert store.load(project["project_id"]) == project


def test_project_store_rejects_duplicate_create(tmp_path):
    store = ProjectStore(tmp_path)
    project = minimal_project()
    store.create(project)
    with pytest.raises(FileExistsError):
        store.create(project)


def test_project_store_rejects_invalid_project_before_write(tmp_path):
    store = ProjectStore(tmp_path)
    project = minimal_project()
    project["name"] = ""
    with pytest.raises(ProjectValidationError):
        store.create(project)
    assert not (tmp_path / "kelp-lab-alpha").exists()


def test_project_store_save_is_atomic_and_round_trips(tmp_path):
    store = ProjectStore(tmp_path)
    project = minimal_project()
    store.create(project)
    updated = dict(project, description="Updated objective.")
    digest = store.save(updated)
    assert len(digest) == 64
    assert store.load(project["project_id"])["description"] == "Updated objective."


def test_project_store_rejects_path_traversal(tmp_path):
    store = ProjectStore(tmp_path)
    with pytest.raises(ValueError, match="project_id"):
        store.load("../outside")


def test_project_integrity_rejects_dangling_current_revision():
    project = minimal_project()
    project["current_design_revision"] = "design-r9999"
    with pytest.raises(ProjectValidationError, match="current_design_revision"):
        validate_project(project)


def test_project_integrity_rejects_unresolved_connection_port():
    project = minimal_project()
    project["design_revisions"][0]["connections"] = [{
        "connection_id": "connection-001",
        "source_component_id": "pump-001",
        "source_port_id": "outlet-001",
        "target_component_id": "tank-001",
        "target_port_id": "inlet-001",
        "domain": "material",
        "medium": "water",
    }]
    with pytest.raises(ProjectValidationError, match="unresolved source port"):
        validate_project(project)


def _connected_project():
    project = minimal_project()
    project["design_revisions"][0]["components"] = [
        {
            "component_id": "pump-001",
            "definition_id": "generic-pump",
            "definition_version": "1.0.0",
            "name": "Transfer pump",
            "category": "pump",
            "parameters": {},
            "ports": [{
                "port_id": "outlet-001",
                "name": "Outlet",
                "direction": "out",
                "domain": "material",
                "medium": "water",
            }],
        },
        {
            "component_id": "tank-001",
            "definition_id": "generic-reservoir",
            "definition_version": "1.0.0",
            "name": "Reservoir",
            "category": "reservoir",
            "parameters": {},
            "ports": [{
                "port_id": "inlet-001",
                "name": "Inlet",
                "direction": "in",
                "domain": "material",
                "medium": "water",
            }],
        },
    ]
    project["design_revisions"][0]["connections"] = [{
        "connection_id": "connection-001",
        "source_component_id": "pump-001",
        "source_port_id": "outlet-001",
        "target_component_id": "tank-001",
        "target_port_id": "inlet-001",
        "domain": "material",
        "medium": "water",
    }]
    return project


def test_project_integrity_accepts_compatible_typed_connection():
    validate_project(_connected_project())


def test_project_integrity_rejects_connection_from_input_port():
    project = _connected_project()
    project["design_revisions"][0]["components"][0]["ports"][0]["direction"] = "in"
    with pytest.raises(ProjectValidationError, match="source port is not an output"):
        validate_project(project)


def test_project_integrity_rejects_connection_medium_mismatch():
    project = _connected_project()
    project["design_revisions"][0]["connections"][0]["medium"] = "carbon_dioxide"
    with pytest.raises(ProjectValidationError, match="source medium mismatch"):
        validate_project(project)


def test_project_integrity_rejects_revision_ancestry_cycle():
    project = minimal_project()
    project["design_revisions"][0]["parent_revision_id"] = "design-r0002"
    project["design_revisions"].append({
        "revision_id": "design-r0002",
        "parent_revision_id": "design-r0001",
        "created_at": "2026-12-29T09:00:00Z",
        "label": "Second concept",
        "components": [],
        "connections": [],
        "maturity": "concept",
    })
    project["current_design_revision"] = "design-r0002"
    with pytest.raises(ProjectValidationError, match="cycle"):
        validate_project(project)
