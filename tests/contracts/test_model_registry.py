import pytest

from gaiagenesis.models.registry import get_model, list_models


def test_registry_exposes_scenario_specific_crop_models_with_explicit_limits():
    asal = list_models(scenario_domain="kenya_asal_field")
    assert [item["model_id"] for item in asal] == ["FAO_AQUACROP_V7_3"]
    assert "hydroponic" in " ".join(asal[0]["limitations"]).lower()

    cea = list_models(scenario_domain="controlled_environment")
    ids = {item["model_id"] for item in cea}
    assert {"ENERGY_CASCADE_AMI_LETTUCE", "KATZIN_2021_GREENHOUSE_TOMATO", "PBR-02", "PBR-03"} <= ids
    greenlight = get_model("KATZIN_2021_GREENHOUSE_TOMATO")
    assert greenlight["canonical_mapping"].startswith("disabled")
    assert greenlight["maturity"] == "IMPLEMENTED"
    assert greenlight["execution_profile"] == "ARCH_EXPLORE"


def test_registry_capability_filter_is_exact_and_deterministic():
    matches = list_models(capability="greenhouse_energy")
    assert [item["model_id"] for item in matches] == ["KATZIN_2021_GREENHOUSE_TOMATO"]
    assert list_models(capability="nutrient_solution_uptake") == []


def test_registry_rejects_unknown_model_id():
    with pytest.raises(KeyError):
        get_model("NOT_A_REAL_MODEL")


def test_model_registry_is_exposed_by_local_application_api(tmp_path):
    import json
    import threading
    from http.server import ThreadingHTTPServer
    from urllib.request import urlopen

    from gaiagenesis.app.web import Handler
    from gaiagenesis.projects.store import ProjectStore

    class TestHandler(Handler):
        store = ProjectStore(tmp_path / "projects")
        data_root = tmp_path

    server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urlopen(f"http://127.0.0.1:{server.server_port}/api/models", timeout=5) as response:
            payload = json.loads(response.read())
        assert response.status == 200
        assert {item["model_id"] for item in payload["models"]} >= {
            "FAO_AQUACROP_V7_3",
            "ENERGY_CASCADE_AMI_LETTUCE",
            "KATZIN_2021_GREENHOUSE_TOMATO",
        }
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_models_cli_lists_scenario_filtered_registry(capsys):
    from gaiagenesis.cli.main import main

    assert main(["models", "--scenario-domain", "kenya_asal_field"]) == 0
    payload = __import__("json").loads(capsys.readouterr().out)
    assert [item["model_id"] for item in payload["models"]] == ["FAO_AQUACROP_V7_3"]


def test_registry_covers_core_pbr_and_habitat_adapters_without_overstating_scope():
    all_models = {item["model_id"]: item for item in list_models()}
    assert {"PBR-02", "PBR-02/PBR-04", "PBR-03", "PBR-05", "PBR-06", "SIMOC-ABM", "CNW_GRASS_ADEL_WHEAT"} <= set(all_models)
    assert "Synechococcus elongatus PCC 7942" in all_models["PBR-03"]["crop_or_subject"]
    assert "Recommendations only; never issues actuator commands." in all_models["PBR-05"]["limitations"]
    assert "no phosphorus state" in all_models["CNW_GRASS_ADEL_WHEAT"]["canonical_mapping"]


def test_registry_uses_maturity_labels_separately_from_execution_profile():
    allowed_maturity = {"IMPLEMENTED", "TESTED", "CALIBRATED", "VALIDATED"}
    for model in list_models():
        assert model["maturity"] in allowed_maturity
        assert model["execution_profile"] in {"ARCH_EXPLORE", "ACCOUNTING_ONLY"}


def test_registry_exposes_lumped_thermal_screening_with_arch_explore_profile():
    model = get_model("GAIAGENESIS_THERMAL_RC_V1")
    assert model["adapter_path"] == "adapters/thermal_rc/runner.py"
    assert model["maturity"] == "IMPLEMENTED"
    assert model["execution_profile"] == "ARCH_EXPLORE"
    assert "No calibration or validation evidence" in " ".join(model["limitations"])


def test_registry_exposes_engineering_screening_without_claiming_structural_solver():
    model = get_model("GAIAGENESIS_ENGINEERING_SCREENING_V1")
    assert {"hydrostatic_pressure_screening", "buoyancy_screening", "darcy_weisbach_pipe_loss"} <= set(model["capabilities"])
    assert model["maturity"] == "IMPLEMENTED"
    assert model["execution_profile"] == "ARCH_EXPLORE"
    limitations = " ".join(model["limitations"]).lower()
    assert "structural analysis" in limitations
    assert "cavitation" in limitations



def test_registry_exposes_measured_ccmp1629_response_without_claiming_validation():
    model = get_model("CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1")
    assert model["maturity"] == "TESTED"
    assert model["execution_profile"] == "ARCH_EXPLORE"
    assert model["adapter_path"] == "adapters/ccmp1629_series4a/runner.py"
    assert "Synechococcus elongatus CCMP1629" in model["crop_or_subject"]
    assert "PCC 7942" in " ".join(model["limitations"])
    assert "mechanistic growth-kinetics" in " ".join(model["limitations"])
