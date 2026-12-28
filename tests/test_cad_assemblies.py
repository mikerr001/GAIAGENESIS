from __future__ import annotations

import pytest

from gaiagenesis.projects.cad_assemblies import validate_assembly, validate_transform


IDENTITY = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def test_assembly_validates_placements_and_preserves_explicit_unsolved_mates():
    assembly = {
        "contract_version": "1.0",
        "units": "m",
        "placements": [
            {"component_id": "reactor", "transform": IDENTITY},
            {"component_id": "frame", "transform": [[1, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]},
        ],
        "mates": [{"mate_id": "frame-reactor", "type": "fixed", "components": ["reactor", "frame"]}],
    }
    result = validate_assembly(assembly, {"reactor", "frame"})
    assert result["maturity"] == "IMPLEMENTED"
    assert result["solver_status"] == "NOT_IMPLEMENTED_3D_ASSEMBLY_CONSTRAINT_SOLVER"
    assert len(result["placements"]) == 2


def test_assembly_rejects_unknown_component_and_duplicate_placement():
    assembly = {"contract_version": "1.0", "units": "m", "placements": [{"component_id": "missing", "transform": IDENTITY}], "mates": []}
    with pytest.raises(ValueError, match="unknown component"):
        validate_assembly(assembly, {"reactor"})
    assembly["placements"] = [{"component_id": "reactor", "transform": IDENTITY}, {"component_id": "reactor", "transform": IDENTITY}]
    with pytest.raises(ValueError, match="once"):
        validate_assembly(assembly, {"reactor"})


def test_assembly_rejects_nonrigid_or_reflected_transform():
    with pytest.raises(ValueError, match="orthonormal"):
        validate_transform([[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    with pytest.raises(ValueError, match="determinant"):
        validate_transform([[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])


def test_assembly_rejects_mate_referencing_unplaced_component():
    assembly = {"contract_version": "1.0", "units": "m", "placements": [{"component_id": "reactor", "transform": IDENTITY}], "mates": [{"mate_id": "bad", "type": "fixed", "components": ["reactor", "frame"]}]}
    with pytest.raises(ValueError, match="placed components"):
        validate_assembly(assembly, {"reactor", "frame"})
