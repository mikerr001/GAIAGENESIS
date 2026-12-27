from pathlib import Path
import pytest
from gaiagenesis.scenarios.validation import read_scenario,validate_scenario
from gaiagenesis.core.errors import ScenarioValidationError
ROOT=Path(__file__).resolve().parents[2]
@pytest.mark.parametrize("path",["configs/underwater/reference_scenario.json","configs/asal/reference_scenario.json"])
def test_reference_scenarios_validate(path):
    scenario=read_scenario(ROOT/path)
    assert scenario["execution_profile"]=="ARCH_EXPLORE"
def test_duplicate_boundary_ids_fail():
    scenario=read_scenario(ROOT/"configs/underwater/reference_scenario.json")
    scenario["boundary_conditions"].append(dict(scenario["boundary_conditions"][0]))
    with pytest.raises(ScenarioValidationError,match="Duplicate"):
        validate_scenario(scenario)
