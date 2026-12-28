from __future__ import annotations

import base64
import json
import threading
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

import pytest

from gaiagenesis.app.web import Handler
from gaiagenesis.projects.store import ProjectStore


@pytest.fixture
def api(tmp_path):
    handler = type("TestGAIAGENESISHandler", (Handler,), {
        "store": ProjectStore(tmp_path / "projects"),
        "data_root": tmp_path,
    })
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)


def post(api, path, body):
    request = Request(api + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request) as response:
        return json.loads(response.read())


def test_sketch_solve_and_persist_api(api):
    project = post(api, "/api/projects", {"name": "CAD API", "project_id": "cad-api", "template": "blank"})
    component = post(api, "/api/projects/cad-api/components", {"category": "algal_unit"})["component"]
    sketch = {
        "contract_version": "1.0", "units": "m",
        "points": [{"point_id": "a", "x": 1, "y": 2}],
        "constraints": [{"constraint_id": "fixed-a", "type": "fixed", "points": ["a"], "value": {"x": 0, "y": 0}}],
    }
    solved = post(api, "/api/sketch/solve", sketch)
    assert solved["status"] == "SOLVED"
    saved = post(api, f"/api/projects/cad-api/components/{component['component_id']}/sketches", {"sketch": sketch})
    assert saved["solution"]["status"] == "SOLVED"
    assert saved["design_revision_id"]


def test_assembly_definition_persists_in_project_extension(api):
    post(api, "/api/projects", {"name": "CAD API", "project_id": "cad-api", "template": "blank"})
    component = post(api, "/api/projects/cad-api/components", {"category": "algal_unit"})["component"]
    assembly = {
        "contract_version": "1.0", "units": "m",
        "placements": [{"component_id": component["component_id"], "transform": [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]}],
        "mates": [],
    }
    saved = post(api, "/api/projects/cad-api/assemblies", assembly)
    assert saved["assembly"]["solver_status"] == "NOT_IMPLEMENTED_3D_ASSEMBLY_CONSTRAINT_SOLVER"
    with urlopen(api + "/api/projects/cad-api/assemblies") as response:
        records = json.loads(response.read())["assemblies"]
    assert saved["design_revision_id"] in records


def test_cad_artifact_endpoint_persists_and_serves_step(api):
    post(api, "/api/projects", {"name": "CAD API", "project_id": "cad-api", "template": "blank"})
    component = post(api, "/api/projects/cad-api/components", {"category": "algal_unit"})["component"]
    step = b"ISO-10303-21;\nHEADER;\nENDSEC;\nDATA;\nENDSEC;\nEND-ISO-10303-21;\n"
    stl = b"binary-stl".ljust(84, b"\0")
    saved = post(api, "/api/projects/cad-api/cad-artifacts", {
        "component_id": component["component_id"],
        "geometry": {"shape": "rectangular", "length_m": 1, "width_m": 2, "height_m": 3},
        "kernel": "test-kernel", "kernel_version": "1.0", "input_sha256": "a" * 64,
        "step_base64": base64.b64encode(step).decode(),
        "stl_base64": base64.b64encode(stl).decode(),
    })
    assert saved["artifact"]["brep"]["role"] == "AUTHORITATIVE_NEUTRAL_BREP"
    with urlopen(api + f"/api/projects/cad-api/cad-artifacts/{saved['artifact']['artifact_id']}/model.step") as response:
        assert response.read() == step
