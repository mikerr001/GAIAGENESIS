import json
from pathlib import Path
import pytest
from gaiagenesis.core.errors import ScenarioValidationError
from gaiagenesis.scenarios.validation import read_scenario,validate_scenario
ROOT=Path(__file__).resolve().parents[2]
@pytest.mark.parametrize("path",[ROOT/"configs/underwater/reference_scenario.json",ROOT/"configs/asal/reference_scenario.json"])
def test_synthetic_fixtures_validate(path):
    scenario=read_scenario(path); assert scenario["evidence"]["scenario_fixture"]=="SYNTHETIC"
def test_missing_required_field_fails():
    with pytest.raises(ScenarioValidationError): validate_scenario({"schema_version":"1.0"})
def test_unknown_field_fails_closed():
    scenario=read_scenario(ROOT/"configs/asal/reference_scenario.json"); scenario["unreviewed_magic"]=7
    with pytest.raises(ScenarioValidationError,match="Additional properties"): validate_scenario(scenario)
def test_non_finite_initial_state_fails_semantically():
    scenario=read_scenario(ROOT/"configs/asal/reference_scenario.json"); scenario["initial_state"]["bad"]=float("nan")
    with pytest.raises(ScenarioValidationError): validate_scenario(scenario)
def test_non_finite_boundary_value_fails_semantically():
    scenario=read_scenario(ROOT/"configs/asal/reference_scenario.json"); scenario["boundary_conditions"][0]["value"]=float("inf")
    with pytest.raises(ScenarioValidationError,match="finite"): validate_scenario(scenario)
def test_duplicate_boundary_ids_fail_semantically():
    scenario=read_scenario(ROOT/"configs/asal/reference_scenario.json")
    scenario["boundary_conditions"][1]["parameter_id"]=scenario["boundary_conditions"][0]["parameter_id"]
    with pytest.raises(ScenarioValidationError,match="Duplicate"): validate_scenario(scenario)
def test_root_and_packaged_schemas_stay_identical():
    root=ROOT/"schemas/scenario.schema.json"; packaged=ROOT/"src/gaiagenesis/schemas/scenario.schema.json"
    assert json.loads(root.read_text())==json.loads(packaged.read_text())
