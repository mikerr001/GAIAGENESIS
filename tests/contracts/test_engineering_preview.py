import json
import threading
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import pytest

from gaiagenesis.projects.factory import new_project
from gaiagenesis.projects.design import add_component, connect_components, update_component_geometry, geometry_report, create_design_revision
from gaiagenesis.projects.studies import preflight, execute_design_study, canonical_hash
from gaiagenesis.projects.store import ProjectStore
from gaiagenesis.projects.requirements import add_requirement, update_scenario
from gaiagenesis.app.web import Handler


def test_underwater_template_is_schema_valid_and_instantiated():
    project = new_project("Underwater Lab", "underwater-lab", "underwater", "Study enclosed crop production.")
    ProjectStore._encode(project)
    revision = project["design_revisions"][0]
    assert {c["category"] for c in revision["components"]} == {"enclosure", "crop_unit", "algal_unit", "reservoir", "pump"}
    assert project["system_context"]["deployment_environment"] == "underwater"


def test_kenya_asal_template_records_local_boundary_constraints():
    project = new_project("ASAL Lab", "asal-lab", "kenya_asal")
    assert project["system_context"]["deployment_environment"] == "semi_arid"
    assert any("Dust" in x for x in project["system_context"]["primary_constraints"])
    assert any("Solar" in x for x in project["system_context"]["primary_constraints"])


def test_component_geometry_and_design_revision_are_reproducible():
    project = new_project("Geometry", "geometry-lab", "blank")
    enclosure = add_component(project, "enclosure", "Main enclosure")
    original_revision_id = project["current_design_revision"]
    original_length = project["design_revisions"][0]["components"][0]["geometry"]["length_m"]
    update_component_geometry(project, enclosure["component_id"], {"shape": "rectangular", "length_m": 3, "width_m": 2, "height_m": 1.5})
    assert project["current_design_revision"] != original_revision_id
    assert project["design_revisions"][0]["components"][0]["geometry"]["length_m"] == original_length
    geometry_revision_id = project["current_design_revision"]
    report = geometry_report(project)
    assert report["components"][0]["envelope_volume_m3"] == pytest.approx(9.0)
    assert report["components"][0]["envelope_surface_area_m2"] == pytest.approx(27.0)
    revision = create_design_revision(project, "Larger enclosure", "Changed dimensions.")
    assert revision["parent_revision_id"] == geometry_revision_id
    assert revision["components"][0]["geometry"]["length_m"] == 3


def test_typed_connections_are_accepted_and_wrong_direction_rejected():
    project = new_project("Graph", "graph-lab", "blank")
    pump = add_component(project, "pump")
    tank = add_component(project, "reservoir")
    connection = connect_components(project, pump["component_id"], "outlet", tank["component_id"], "inlet")
    assert connection["medium"] == "water"
    with pytest.raises(ValueError, match="Source port must be output"):
        connect_components(project, pump["component_id"], "inlet", tank["component_id"], "inlet")


def test_design_study_creates_hash_pinned_receipt(tmp_path):
    project = new_project("Study", "study-lab", "underwater")
    result = execute_design_study(project, tmp_path)
    receipt = result["receipt"]
    assert receipt["maturity"] == "IMPLEMENTED"
    assert receipt["design_hash"] == preflight(project)["design_hash"]
    assert len(receipt["receipt_sha256"]) == 64
    saved = json.loads(open(result["path"], encoding="utf-8").read())
    assert saved["run_id"] == receipt["run_id"]


def test_web_api_create_edit_geometry_and_execute(tmp_path):
    store = ProjectStore(tmp_path / "projects")
    data_root = tmp_path
    handler = type("TestHandler", (Handler,), {"store": store, "data_root": data_root})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    def request(path, method="GET", body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=3) as response:
            return response.status, json.loads(response.read())
    try:
        status, example = request("/api/templates/resource-accounting")
        assert status == 200
        assert {pool["resource_id"] for pool in example["state"]["pools"]} == {"C", "N", "P", "O", "H2O"}
        status, created = request("/api/projects", "POST", {"name":"Web Demo","project_id":"web-demo","template":"underwater","objective":"Prototype"})
        assert status == 201
        status, exported = request("/api/projects/web-demo/export")
        assert status == 200 and exported["project_id"] == "web-demo"
        imported = dict(exported, project_id="imported-demo", name="Imported Demo")
        status, imported_result = request("/api/import", "POST", imported)
        assert status == 201 and imported_result["project"]["project_id"] == "imported-demo"
        status, requirement = request("/api/projects/web-demo/requirements", "POST", {"statement":"The enclosure shall be inspectable.","category":"operability","priority":"must"})
        assert status == 201
        scenario_id = created["project"]["scenarios"][0]["scenario_id"]
        status, scenario = request(f"/api/projects/web-demo/scenarios/{scenario_id}", "PUT", {"boundary_conditions":{"depth":{"value":8,"unit":"m","evidence_class":"ASSUMED"}},"time_basis":"24-hour day"})
        assert status == 200
        component = created["project"]["design_revisions"][0]["components"][0]
        status, updated = request(f"/api/projects/web-demo/components/{component['component_id']}/geometry", "PUT", {"shape":"rectangular","length_m":4,"width_m":2,"height_m":1})
        assert status == 200
        status, report = request("/api/projects/web-demo/geometry")
        assert report["components"][0]["envelope_volume_m3"] == 8
        status, run = request("/api/projects/web-demo/runs", "POST", {"scenario_id":created["project"]["scenarios"][0]["scenario_id"], "coupled_balance":synthetic_balance_model()})
        assert status == 201
        assert run["receipt"]["resource_accounting"]["result"]["conservation_passed"] is True
        status, revision = request("/api/projects/web-demo/revisions", "POST", {"label":"Geometry variant","change_summary":"Second design iteration"})
        assert status == 201
        status, updated = request(f"/api/projects/web-demo/components/{component['component_id']}/geometry", "PUT", {"shape":"rectangular","length_m":5,"width_m":2,"height_m":1})
        assert status == 200
        alternate_model = synthetic_balance_model()
        alternate_model["fluxes"][1]["rate"] = 0.02
        status, second_run = request("/api/projects/web-demo/runs", "POST", {"scenario_id":scenario_id, "coupled_balance":alternate_model})
        assert status == 201
        status, history = request("/api/projects/web-demo/runs")
        assert len(history["runs"]) == 2
        left, right = history["runs"][0]["run_id"], history["runs"][1]["run_id"]
        status, comparison = request(f"/api/projects/web-demo/compare?left={left}&right={right}")
        assert status == 200
        assert comparison["difference_m3"] != 0
        assert comparison["resource_comparison_status"] == "AVAILABLE"
        assert abs(comparison["resource_pool_differences_kg"]["crop-carbon"]) == pytest.approx(0.01)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_requirement_and_scenario_authoring_round_trip():
    project = new_project("Requirements", "requirements-lab", "kenya_asal")
    requirement = add_requirement(project, "The system shall record water inventory.", "functional", "must")
    scenario = project["scenarios"][0]
    updated = update_scenario(project, scenario["scenario_id"], {
        "ambient_temperature": {"value": 38, "unit": "degC", "evidence_class": "ASSUMED"},
        "solar_irradiance": {"value": 650, "unit": "W/m2", "evidence_class": "ASSUMED"},
    }, "24-hour operating day")
    ProjectStore._encode(project)
    assert requirement["priority"] == "must"
    assert updated["boundary_conditions"]["ambient_temperature"]["value"] == 38
    assert updated["time_basis"] == "24-hour operating day"


def test_browser_root_serves_real_application(tmp_path):
    store = ProjectStore(tmp_path / "projects")
    handler = type("TestHandler", (Handler,), {"store": store, "data_root": tmp_path})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urlopen(f"http://127.0.0.1:{server.server_port}/", timeout=3) as response:
            page = response.read().decode("utf-8")
            assert response.status == 200
            assert "GAIAGENESIS" in page
            assert "Engineering design" in page
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_preflight_blocks_invalid_component_geometry():
    project = new_project("Invalid geometry", "invalid-geometry", "blank")
    component = add_component(project, "enclosure")
    component["geometry"] = {"shape": "rectangular", "length_m": 2, "width_m": 1}
    result = preflight(project)
    assert result["ready"] is False
    assert any("height_m" in item for item in result["blockers"])


def test_run_receipt_hash_is_reproducible(tmp_path):
    from gaiagenesis.projects.studies import canonical_hash
    project = new_project("Receipt", "receipt-lab", "underwater")
    receipt = execute_design_study(project, tmp_path)["receipt"]
    without_hash = dict(receipt)
    digest = without_hash.pop("receipt_sha256")
    assert digest == canonical_hash(without_hash)


def synthetic_balance_model():
    return {
        "model_id": "synthetic-algae-crop-carbon-ledger",
        "duration": 1,
        "time_unit": "day",
        "state": {
            "state_id": "synthetic-carbon-state",
            "state_version": "1.0",
            "pools": [
                {"pool_id": "dic-carbon", "resource_id": "C", "quantity": 1, "unit": "kg", "evidence_class": "SYNTHETIC"},
                {"pool_id": "algae-carbon", "resource_id": "C", "quantity": 0.5, "unit": "kg", "evidence_class": "SYNTHETIC"},
                {"pool_id": "crop-carbon", "resource_id": "C", "quantity": 0.3, "unit": "kg", "evidence_class": "SYNTHETIC"},
            ],
        },
        "fluxes": [
            {"flux_id": "dic-to-algae", "resource_id": "C", "source_pool": "dic-carbon", "destination_pool": "algae-carbon", "rate": 0.1, "rate_unit": "kg/day", "evidence_class": "SYNTHETIC", "process_id": "algae-loop"},
            {"flux_id": "algae-to-crop", "resource_id": "C", "source_pool": "algae-carbon", "destination_pool": "crop-carbon", "rate": 0.01, "rate_unit": "kg/day", "evidence_class": "SYNTHETIC", "process_id": "algae-crop-transfer"},
        ],
    }


def test_design_study_executes_packaged_canonical_resource_accounting(tmp_path):
    from importlib.resources import files
    project = new_project("Coupled ledger", "coupled-ledger", "underwater")
    model = json.loads(files("gaiagenesis.examples").joinpath("algae_crop_synthetic.json").read_text(encoding="utf-8"))
    result = execute_design_study(project, tmp_path, coupled_balance_input=model)
    accounting = result["receipt"]["resource_accounting"]
    assert accounting["result"]["conservation_passed"] is True
    assert accounting["result"]["interpretation"] == "ELEMENTAL_RESOURCE_TRANSFER_ACCOUNTING_ONLY_NOT_BIOLOGICAL_KINETICS"
    assert {pool["resource_id"] for pool in model["state"]["pools"]} == {"C", "N", "P", "O", "H2O"}
    assert accounting["input_hash"] == canonical_hash(model)
    assert accounting["input"] == model
    assert result["receipt"]["design_snapshot"]["revision_id"] == result["receipt"]["design_revision_id"]
    assert result["receipt"]["scenario_snapshot"]["scenario_id"] == result["receipt"]["scenario_id"]


def test_design_revision_can_preserve_existing_connection_identity():
    from gaiagenesis.projects.design import current_revision
    project = new_project("Revision graph", "revision-graph", "blank")
    pump = add_component(project, "pump")
    reservoir = add_component(project, "reservoir")
    connect_components(project, pump["component_id"], "outlet", reservoir["component_id"], "inlet")
    prior = current_revision(project)
    cloned = create_design_revision(project, "Graph variant", "Preserve topology.")
    assert cloned["connections"] == prior["connections"]
    assert cloned["connections"][0]["connection_id"] == prior["connections"][0]["connection_id"]


def test_energy_and_supervisory_signal_ports_connect():
    project = new_project("Controls", "controls-lab", "blank")
    power = add_component(project, "energy")
    pump = add_component(project, "pump")
    sensor = add_component(project, "sensor")
    controller = add_component(project, "controller")
    power_link = connect_components(project, power["component_id"], "power_out", pump["component_id"], "power_in")
    measurement_link = connect_components(project, sensor["component_id"], "signal_out", controller["component_id"], "signal_in")
    control_link = connect_components(project, controller["component_id"], "control_out", pump["component_id"], "control_in")
    assert power_link["domain"] == "energy"
    assert measurement_link["medium"] == "measurement"
    assert control_link["medium"] == "control"
