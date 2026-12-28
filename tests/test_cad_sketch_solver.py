from __future__ import annotations

import pytest

from gaiagenesis.projects.cad_sketches import solve_sketch, validate_sketch


def test_fully_fixed_two_point_sketch_solves():
    sketch = {
        "contract_version": "1.0",
        "units": "m",
        "points": [{"point_id": "p1", "x": 1.0, "y": 2.0}, {"point_id": "p2", "x": 4.0, "y": 6.0}],
        "constraints": [
            {"constraint_id": "fix-a", "type": "fixed", "points": ["p1"], "value": {"x": 0.0, "y": 0.0}},
            {"constraint_id": "fix-b", "type": "fixed", "points": ["p2"], "value": {"x": 3.0, "y": 4.0}},
        ],
    }
    result = solve_sketch(sketch)
    assert result["status"] == "SOLVED"
    assert result["degrees_of_freedom"] == 0
    assert result["points"][1]["x"] == pytest.approx(3.0, abs=1e-7)
    assert result["points"][1]["y"] == pytest.approx(4.0, abs=1e-7)


def test_distance_constraint_reports_remaining_degrees_of_freedom():
    sketch = {
        "contract_version": "1.0",
        "units": "m",
        "points": [{"point_id": "a", "x": 0.0, "y": 0.0}, {"point_id": "b", "x": 2.0, "y": 1.0}],
        "constraints": [
            {"constraint_id": "anchor", "type": "fixed", "points": ["a"], "value": {"x": 0.0, "y": 0.0}},
            {"constraint_id": "length", "type": "distance", "points": ["a", "b"], "value": 1.0},
        ],
    }
    result = solve_sketch(sketch)
    assert result["status"] == "UNDER_CONSTRAINED"
    assert result["degrees_of_freedom"] == 1
    assert result["max_residual"] <= 1e-8


def test_sketch_without_constraints_is_under_constrained():
    result = solve_sketch({"contract_version": "1.0", "units": "m", "points": [{"point_id": "a", "x": 1, "y": 2}], "constraints": []})
    assert result["status"] == "UNDER_CONSTRAINED"
    assert result["degrees_of_freedom"] == 2


def test_sketch_rejects_duplicate_points_and_unknown_constraint_types():
    duplicate = {"contract_version": "1.0", "units": "m", "points": [{"point_id": "a", "x": 0, "y": 0}, {"point_id": "a", "x": 1, "y": 1}], "constraints": []}
    with pytest.raises(ValueError, match="unique"):
        validate_sketch(duplicate)
    invalid = {"contract_version": "1.0", "units": "m", "points": [{"point_id": "a", "x": 0, "y": 0}], "constraints": [{"constraint_id": "c", "type": "magic", "points": []}]}
    with pytest.raises(ValueError, match="Unsupported"):
        solve_sketch(invalid)


def test_sketch_rejects_invalid_units_and_nonfinite_coordinates():
    with pytest.raises(ValueError, match="metres"):
        validate_sketch({"contract_version": "1.0", "units": "mm", "points": [{"point_id": "a", "x": 0, "y": 0}], "constraints": []})
    with pytest.raises(ValueError, match="finite"):
        validate_sketch({"contract_version": "1.0", "units": "m", "points": [{"point_id": "a", "x": float("nan"), "y": 0}], "constraints": []})


def test_sketch_validates_line_segment_references():
    sketch = {
        "contract_version": "1.0", "units": "m",
        "points": [{"point_id": "a", "x": 0, "y": 0}, {"point_id": "b", "x": 1, "y": 0}],
        "segments": [{"segment_id": "edge", "points": ["a", "b"]}],
        "constraints": [{"constraint_id": "horizontal-edge", "type": "horizontal", "points": ["a", "b"]}],
    }
    assert solve_sketch(sketch)["status"] == "UNDER_CONSTRAINED"
    sketch["segments"][0]["points"] = ["a", "missing"]
    with pytest.raises(ValueError, match="existing points"):
        validate_sketch(sketch)
