import pytest

from gaiagenesis.models.registry import get_model, list_models


def test_registry_exposes_scenario_specific_crop_models_with_explicit_limits():
    asal = list_models(scenario_domain="kenya_asal_field")
    assert [item["model_id"] for item in asal] == ["FAO_AQUACROP_V7_3"]
    assert "hydroponic" in " ".join(asal[0]["limitations"]).lower()

    cea = list_models(scenario_domain="controlled_environment")
    ids = {item["model_id"] for item in cea}
    assert ids == {"ENERGY_CASCADE_AMI_LETTUCE", "KATZIN_2021_GREENHOUSE_TOMATO"}
    greenlight = get_model("KATZIN_2021_GREENHOUSE_TOMATO")
    assert greenlight["canonical_mapping"].startswith("disabled")
    assert greenlight["maturity"] == "ARCH_EXPLORE"


def test_registry_capability_filter_is_exact_and_deterministic():
    matches = list_models(capability="greenhouse_energy")
    assert [item["model_id"] for item in matches] == ["KATZIN_2021_GREENHOUSE_TOMATO"]
    assert list_models(capability="nutrient_solution_uptake") == []


def test_registry_rejects_unknown_model_id():
    with pytest.raises(KeyError):
        get_model("NOT_A_REAL_MODEL")
