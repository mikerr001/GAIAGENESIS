import threading
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError

from gaiagenesis.app.web import Handler
from gaiagenesis.projects.store import ProjectStore


def test_home_links_to_optional_cad_workbench_and_route_is_explicit(tmp_path):
    handler = type(
        "CadRouteTestHandler",
        (Handler,),
        {"store": ProjectStore(tmp_path / "projects"), "data_root": tmp_path},
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(base + "/", timeout=3) as response:
            html = response.read().decode("utf-8")
        assert 'href="/cad/"' in html

        try:
            with urlopen(base + "/cad/", timeout=3) as response:
                status = response.status
                content = response.read()
        except HTTPError as error:
            status = error.code
            content = error.read()

        assert status in {200, 503}
        if status == 503:
            assert b"CAD workbench not built" in content
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_cad_geometry_project_route_forks_revision_and_persists_si_dimensions(tmp_path):
    import json
    from urllib.request import Request

    handler = type(
        "CadProjectBridgeTestHandler",
        (Handler,),
        {"store": ProjectStore(tmp_path / "projects"), "data_root": tmp_path},
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        def call(path, method="GET", body=None):
            data = None if body is None else json.dumps(body).encode()
            request = Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
            with urlopen(request, timeout=3) as response:
                return response.status, json.loads(response.read())

        _, created = call("/api/projects", "POST", {
            "name": "CAD Bridge", "project_id": "cad-bridge-test", "template": "blank", "objective": "Bridge test"
        })
        _, component = call("/api/projects/cad-bridge-test/components", "POST", {"category": "reservoir"})
        component_id = component["component"]["component_id"]
        _, before = call("/api/projects/cad-bridge-test")
        old_revision = before["project"]["current_design_revision"]

        _, saved = call(
            f"/api/projects/cad-bridge-test/components/{component_id}/geometry",
            "PUT",
            {"shape": "cylindrical", "diameter_m": 1.5, "height_m": 2.0},
        )
        _, after = call("/api/projects/cad-bridge-test")
        project = after["project"]
        assert project["current_design_revision"] != old_revision
        current = next(r for r in project["design_revisions"] if r["revision_id"] == project["current_design_revision"])
        target = next(c for c in current["components"] if c["component_id"] == component_id)
        assert target["geometry"] == {"shape": "cylindrical", "diameter_m": 1.5, "height_m": 2.0}
        assert saved["geometry"]["shape"] == "cylindrical"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
