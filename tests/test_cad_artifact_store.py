from __future__ import annotations

import base64
import hashlib
import json

import pytest

from gaiagenesis.projects.cad_artifacts import persist_cad_artifacts


def _payload():
    step = b"ISO-10303-21;\nHEADER;\nENDSEC;\nDATA;\nENDSEC;\nEND-ISO-10303-21;\n"
    stl = b"GAIAGENESIS binary STL fixture".ljust(84, b"\0")
    mesh = b"$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$Nodes\n3\n1 0 0 0\n2 1 0 0\n3 0 1 0\n$EndNodes\n$Elements\n1\n1 2 0 1 2 3\n$EndElements\n"
    return {
        "kernel": "replicad",
        "kernel_version": "1.2.2",
        "input_sha256": "a" * 64,
        "step_base64": base64.b64encode(step).decode("ascii"),
        "stl_base64": base64.b64encode(stl).decode("ascii"),
        "solver_mesh": {
            "format": "msh",
            "units": "m",
            "coordinate_system": "right-handed Cartesian XYZ",
            "content_base64": base64.b64encode(mesh).decode("ascii"),
            "producer": "test-fixture",
            "producer_version": "1.0",
            "node_count": 3,
            "element_count": 1,
        },
    }


def test_persists_step_brep_stl_and_connectivity_checked_solver_mesh(tmp_path):
    payload = _payload()
    artifact = persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", payload)
    root = tmp_path / "cad-project" / "cad" / "artifacts" / artifact["artifact_sha256"]

    assert (root / "model.step").read_bytes() == base64.b64decode(payload["step_base64"])
    assert (root / "display.stl").read_bytes() == base64.b64decode(payload["stl_base64"])
    assert (root / "solver_mesh.msh").read_bytes() == base64.b64decode(payload["solver_mesh"]["content_base64"])
    manifest = json.loads((root / "manifest.json").read_text())
    assert manifest["brep"]["role"] == "AUTHORITATIVE_NEUTRAL_BREP"
    assert manifest["solver_mesh_status"] == "FORMAT_AND_CONNECTIVITY_CHECKED"
    assert manifest["solver_mesh"]["node_count"] == 3
    assert manifest["solver_mesh"]["element_count"] == 1
    assert manifest["solver_mesh"]["validation"]["element_types"] == {"2": 1}
    assert manifest["solver_mesh"]["sha256"] == hashlib.sha256(base64.b64decode(payload["solver_mesh"]["content_base64"])).hexdigest()


def test_content_addressed_artifact_is_idempotent(tmp_path):
    first = persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", _payload())
    second = persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", _payload())
    assert first["artifact_sha256"] == second["artifact_sha256"]
    assert first["storage_relative_path"] == second["storage_relative_path"]


@pytest.mark.parametrize("field,value", [
    ("kernel_version", ""),
    ("input_sha256", "not-a-hash"),
    ("step_base64", "%%%"),
])
def test_rejects_invalid_artifact_metadata_or_encoding(tmp_path, field, value):
    payload = _payload()
    payload[field] = value
    with pytest.raises(ValueError):
        persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", payload)


def test_solver_mesh_requires_explicit_supported_format_and_units(tmp_path):
    payload = _payload()
    payload["solver_mesh"]["format"] = "obj"
    with pytest.raises(ValueError, match="format"):
        persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", payload)
    payload = _payload()
    payload["solver_mesh"]["units"] = "unknown"
    with pytest.raises(ValueError, match="units"):
        persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", payload)


def test_artifact_rejects_declared_mesh_count_mismatch(tmp_path):
    payload = _payload()
    payload["solver_mesh"]["node_count"] = 4
    with pytest.raises(ValueError, match="does not match parsed mesh content"):
        persist_cad_artifacts(tmp_path, "cad-project", "reactor-unit", payload)
